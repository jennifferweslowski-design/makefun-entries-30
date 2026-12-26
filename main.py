"""Pump.fun 6H paper sprint bot: dip-buying rotation.

Strategy, in my own design: a coin only becomes a buy candidate once
it has a real trading history on its curve -- enough trades, enough
quote reserves that an order is not buying air -- and its price has
pulled back over a lookback window without collapsing: a dip in a
live coin, not a dead one. (A first version chased confirmed rises
and lost money in my replay of the dev window; buying strength meant
buying tops.) Buys are a fixed slice of the 10 SOL stake, at most
five positions open, and the bot keeps rotating so it trades many
distinct mints over the window rather than marrying one coin.

Exits are mechanical: a trailing stop that arms once a position is
comfortably in profit, a hard stop below entry, a take-profit level,
and a maximum holding age so dead coins free their slot for the next
candidate. Everything is deterministic; identical batches give
identical orders.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bot  # noqa: E402

LAMPORTS = makefun_bot.LAMPORTS_PER_SOL

STAKE = LAMPORTS // 10           # 0.1 SOL per position
MIN_CAP = LAMPORTS // 100        # size cap must allow at least 0.01 SOL
MIN_TRADES = 60                  # trades seen before a coin is eligible
MIN_RESERVES = LAMPORTS * 8      # real quote reserves floor (8 SOL)
LOOKBACK = 6                     # price samples kept per mint
DIP_HI = 92                      # price at most 92% of lookback start
DIP_LO = 55                      # but not below 55%: dipped, not dead
HARD_STOP = 78                   # sell at 78% of entry price
TRAIL_ARM = 118                  # trailing stop arms at +18%
TRAIL_KEEP = 88                  # then sell on a fall to 88% of the peak
TAKE_PROFIT = 145                # sell at 145% of entry price
MAX_AGE_SLOTS = 9000             # give up on a position after this long
COOLDOWN_SLOTS = 3000            # wait before rebuying a mint we sold
SLIPPAGE = 10_000

# mint -> {"samples": [(slot, price)], "peak": float, "entry": float,
#          "since": slot, "banned_until": slot}
watch = {}


def price_of(curve):
    if curve.virtual_token_reserves <= 0:
        return 0.0
    return curve.virtual_quote_reserves / curve.virtual_token_reserves


def note_price(mint, slot, price):
    w = watch.setdefault(mint, {"samples": [], "peak": 0.0, "entry": 0.0,
                                "since": 0, "banned_until": -1})
    samples = w["samples"]
    if samples and samples[-1][0] == slot:
        samples[-1] = (slot, price)
    else:
        samples.append((slot, price))
        if len(samples) > LOOKBACK:
            samples.pop(0)
    return w


def dipped(w):
    samples = w["samples"]
    if len(samples) < LOOKBACK:
        return False
    first = samples[0][1]
    last = samples[-1][1]
    if first <= 0:
        return False
    pct = last * 100 // first
    if not (DIP_LO <= pct <= DIP_HI):
        return False
    # The bounce must have started: the latest sample turns back up.
    return samples[-1][1] >= samples[-2][1]


def on_batch(state, batch):
    caps = state.hello["caps"]
    tx = state.tx_fee_lamports()
    free = state.free_cash_lamports()
    slot = state.slot
    orders = []

    # Refresh price samples for every curve touched by this batch.
    touched = set()
    for e in batch["events"]:
        touched.add(e["mint"])
    for m in batch["marks"]:
        touched.add(m["mint"])
    for mint in touched:
        curve = state.curves.get(mint)
        if curve is not None and not curve.complete:
            p = price_of(curve)
            if p > 0:
                note_price(mint, slot, p)

    # Exits first: they free slots and cash for new entries.
    for mint, pos in list(state.positions.items()):
        curve = state.curves.get(mint)
        if curve is None or curve.complete:
            continue
        p = price_of(curve)
        if p <= 0 or pos.token_amount <= 0:
            continue
        w = note_price(mint, slot, p)
        if w["entry"] <= 0:
            w["entry"] = pos.cost_lamports / pos.token_amount
            w["since"] = slot
            w["peak"] = p
        w["peak"] = max(w["peak"], p)
        entry = w["entry"]
        sell = False
        if p * 100 <= entry * HARD_STOP:
            sell = True
        elif p * 100 >= entry * TAKE_PROFIT:
            sell = True
        elif w["peak"] * 100 >= entry * TRAIL_ARM and p * 100 <= w["peak"] * TRAIL_KEEP:
            sell = True
        elif slot - w["since"] > MAX_AGE_SLOTS and p * 100 < entry * 110:
            sell = True
        if sell and len(orders) < caps["max_orders_per_batch"]:
            orders.append({"side": "sell", "mint": mint,
                           "token_amount": pos.token_amount,
                           "max_slippage_bps": SLIPPAGE})
            w["banned_until"] = slot + COOLDOWN_SLOTS
            w["entry"] = 0.0
            w["peak"] = 0.0

    # Entries: strongest confirmed risers first.
    slots = caps["max_open_positions"] - state.committed_position_count()
    if slots > 0:
        candidates = []
        for mint, curve in state.curves.items():
            if curve.complete or mint in state.positions:
                continue
            w = watch.get(mint)
            if w is None or slot < w["banned_until"]:
                continue
            if curve.trades < MIN_TRADES:
                continue
            if curve.real_quote_reserves < MIN_RESERVES:
                continue
            if not dipped(w):
                continue
            depth = w["samples"][-1][1] / w["samples"][0][1]
            candidates.append((depth, mint))
        candidates.sort()
        for gain, mint in candidates:
            if slots <= 0 or len(orders) >= caps["max_orders_per_batch"]:
                break
            cap = state.max_buy_lamports(mint)
            amount = min(STAKE, cap)
            if amount < MIN_CAP or free < amount + tx:
                continue
            orders.append({"side": "buy", "mint": mint,
                           "quote_lamports": amount,
                           "max_slippage_bps": SLIPPAGE})
            w = watch[mint]
            w["entry"] = w["samples"][-1][1]
            w["since"] = slot
            w["peak"] = w["entry"]
            free -= amount + tx
            slots -= 1
    return orders


if __name__ == "__main__":
    makefun_bot.run(on_batch)
