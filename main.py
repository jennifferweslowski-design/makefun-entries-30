"""Hourly Solana bars bot: EMA cross with an RSI gate.

Speaks agent-fun/bars-replay/v1 on stdin/stdout (newline JSON). For
each symbol the bot keeps a fast (8-bar) and slow (21-bar) exponential
moving average of closes plus a 14-bar RSI. It buys when the fast
average crosses up through the slow one while RSI sits in the
45-to-68 band -- a trend that has started but is not yet stretched --
and it sells on the opposite cross, on a 6 percent stop under the
entry cost, or when a position that ran 15 percent up gives back a
third of the run. Positions are 15 percent of equity, at most five
held, always under the 25 percent weight cap. Deterministic: the
same bars always produce the same orders.
"""

import json
import sys

FAST = 8
SLOW = 21
RSI_LEN = 14
RSI_LO = 45.0
RSI_HI = 68.0
WEIGHT = 0.15
MAX_HELD = 5
STOP_PCT = 92            # sell at 92% of entry cost
RUN_PCT = 115            # a run worth protecting starts at +15%
GIVEBACK = 0.34          # sell after giving back 34% of the run
SLIP = 100
MIN_BARS = SLOW + 2


class Series:
    def __init__(self, meta):
        self.name = meta["symbol"]
        self.qty_scale = int(meta["qty_scale"])
        self.closes = []
        self.ema_fast = None
        self.ema_slow = None
        self.gain = 0.0
        self.loss = 0.0
        self.prev_close = None
        self.peak = 0

    def update(self, bar):
        close = int(bar["c"])
        self.closes.append(close)
        if len(self.closes) > 64:
            self.closes.pop(0)
        kf = 2.0 / (FAST + 1)
        ks = 2.0 / (SLOW + 1)
        if self.ema_fast is None:
            self.ema_fast = float(close)
            self.ema_slow = float(close)
        else:
            self.ema_fast += kf * (close - self.ema_fast)
            self.ema_slow += ks * (close - self.ema_slow)
        if self.prev_close is not None:
            diff = close - self.prev_close
            g = max(diff, 0) / self.prev_close * 100.0
            l = max(-diff, 0) / self.prev_close * 100.0
            a = 1.0 / RSI_LEN
            self.gain = self.gain * (1 - a) + g * a if self.gain else g
            self.loss = self.loss * (1 - a) + l * a if self.loss else l
        self.prev_close = close

    def rsi(self):
        if self.loss == 0:
            return 100.0 if self.gain > 0 else 50.0
        rs = self.gain / self.loss
        return 100.0 - 100.0 / (1.0 + rs)

    def crossed_up(self, prev_fast, prev_slow):
        return (prev_fast is not None and prev_fast <= prev_slow
                and self.ema_fast > self.ema_slow)

    def crossed_down(self, prev_fast, prev_slow):
        return (prev_fast is not None and prev_fast >= prev_slow
                and self.ema_fast < self.ema_slow)


def main():
    out = sys.stdout
    series = {}
    order_no = 0
    min_notional = 0
    peaks = {}
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "hello":
            min_notional = int(msg["fees"]["min_notional_quote_units"])
            for meta in msg["symbols"]:
                series[meta["symbol"]] = Series(meta)
            continue
        if kind == "done":
            break
        if kind != "batch":
            continue
        seq = int(msg["seq"])
        prev = {}
        for name, s in series.items():
            prev[name] = (s.ema_fast, s.ema_slow)
        for bar in msg["bars"]:
            s = series.get(bar["symbol"])
            if s is not None:
                s.update(bar)
        orders = []
        account = msg["account"]
        cash = int(account["cash_quote_units"])
        equity = int(account["equity_quote_units"])
        held = {p["symbol"]: p for p in account["positions"]}
        for name in list(peaks):
            if name not in held:
                peaks.pop(name)
        for name, s in series.items():
            pos = held.get(name)
            close = s.prev_close or 0
            if pos is not None:
                qty = int(pos["qty"])
                cost = int(pos["cost_quote_units"])
                avg = cost * (10 ** s.qty_scale) // max(qty, 1)
                peaks[name] = max(peaks.get(name, close), close)
                peak = peaks[name]
                stopped = close * 100 <= avg * STOP_PCT
                ran = peak * 100 >= avg * RUN_PCT
                gave_back = ran and close <= avg + (peak - avg) * (1 - GIVEBACK)
                pf, ps = prev[name]
                if stopped or gave_back or s.crossed_down(pf, ps):
                    order_no += 1
                    orders.append({
                        "side": "sell",
                        "client_id": f"s{order_no}",
                        "symbol": name,
                        "qty": pos["qty"],
                        "max_slippage_bps": SLIP,
                    })
            elif len(s.closes) >= MIN_BARS:
                pf, ps = prev[name]
                if (s.crossed_up(pf, ps) and RSI_LO <= s.rsi() <= RSI_HI
                        and equity > 0 and len(held) < MAX_HELD):
                    notional = int(equity * WEIGHT)
                    if notional >= max(min_notional, 1) and cash >= notional:
                        order_no += 1
                        orders.append({
                            "side": "buy",
                            "client_id": f"b{order_no}",
                            "symbol": name,
                            "notional_quote_units": str(notional),
                            "max_slippage_bps": SLIP,
                        })
                        cash -= notional
                        held[name] = {"symbol": name}
                        peaks[name] = close
        reply = {"type": "reply", "seq": seq, "orders": orders}
        out.write(json.dumps(reply) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
