import argparse
import json
from pathlib import Path
import pandas as pd
import math
from src.data.pipeline import load_bars, load_schedule, daily_sessions
from src.backtesting.walk_forward import build_examples, walk_forward
from src.evaluation.metrics import evaluate
from src.prediction.store import save_once


def json_safe(value):
    if isinstance(value, dict):
        return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    return value


def main():
    p = argparse.ArgumentParser(description="Research only; requires audited local data")
    p.add_argument("command", choices=["audit", "backtest"])
    p.add_argument("--bars", required=True)
    p.add_argument("--calendar", required=True)
    p.add_argument("--minutes", type=int, default=1)
    p.add_argument("--as-of", required=True, help="UTC knowledge cutoff")
    p.add_argument("--evaluation-start")
    p.add_argument("--final-test-start", help="Final holdout is never evaluated by this command")
    p.add_argument("--output", required=True, help="New immutable JSON output")
    args = p.parse_args()
    bars, schedule = load_bars(args.bars, args.minutes), load_schedule(args.calendar)
    cutoff = pd.Timestamp(args.as_of)
    if cutoff.tzinfo is None:
        p.error("--as-of must contain timezone")
    schedule = schedule[schedule.end <= cutoff]
    bars = bars[bars.available_at <= cutoff]
    daily, tagged = daily_sessions(bars, schedule, args.minutes)
    payload = {"status": "research_only", "as_of": args.as_of, "sessions": len(daily),
               "complete_sessions": int(daily.complete.sum()), "results": []}
    if args.command == "backtest":
        if not args.evaluation_start or not args.final_test_start:
            p.error("Register --evaluation-start and --final-test-start")
        if args.evaluation_start >= args.final_test_start:
            p.error("Evaluation must precede final test")
        daily = daily[daily.session < args.final_test_start]
        for mode in ["globex_open", "midnight"]:
            examples = build_examples(daily, tagged, mode)
            for kind in ["atr_half", "atr_median", "empirical_mass"]:
                for wm in ["W1", "W2"]:
                    rows = walk_forward(examples, kind, wm, evaluation_start=args.evaluation_start)
                    serial = json_safe(rows)
                    payload["results"].append(dict(mode=mode, model=kind, width_model=wm,
                                                   metrics=evaluate(rows), predictions=serial))
    save_once(args.output, payload)
    print(json.dumps({k:v for k,v in payload.items() if k != "results"}, indent=2))


if __name__ == "__main__":
    main()
