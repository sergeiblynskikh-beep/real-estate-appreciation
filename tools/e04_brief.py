"""Read-only E04.5 aggregate report. Use after the runner reports completion."""
import argparse
import json
import re
import tempfile
from pathlib import Path

import pandas as pd


def choose_run(root):
    runs = list(root.glob("E04_diagnostics_*"))
    if len(runs) != 1:
        raise ValueError("Specify one completed E04.5 output folder.")
    return runs[0]


def numbers(row, fields):
    return " ".join("NA" if pd.isna(row[k]) else f"{float(row[k]):.3f}" for k in fields.split())


def brief(folder):
    meta = json.loads((folder / "metadata_PRIVATE.json").read_text(encoding="utf-8"))
    head = meta["git_head"]
    if meta["experiment"] != "E04.5" or not re.fullmatch("[0-9a-f]{40}", head):
        raise ValueError("Wrong stage or revision.")
    gates, intervals, windows, regimes, fits = [
        pd.read_csv(folder / f"E04_{name}.csv")
        for name in ("gates", "intervals", "windows", "regimes", "fit_paired")
    ]
    keys = "tier mode sample predictor_source outcome_source evaluation method".split()
    # E04.5 has 35 native and 280 paired screens. Lagged Zillow lacks shrinkage.
    if len(gates) != 315 or gates.duplicated(keys).any() or gates.ranking_screen_pass.dtype != bool:
        raise ValueError("Invalid gate rows.")
    failed = [k for k in gates if k.endswith("_gate")]
    if len(failed) != 12 or not gates[failed].dtypes.eq(bool).all():
        raise ValueError("Missing or invalid gate flags.")
    if not gates[failed].all(axis=1).equals(gates.ranking_screen_pass):
        raise ValueError("Inconsistent gate flags.")
    passed = gates[gates.ranking_screen_pass]
    out = [f"E04.5 {head} | aggregate extract only | screens passed {len(passed)}/{len(gates)}",
           "Unusable origins across screens (repeats included) " + str((gates.origins-gates.usable).sum())]
    for _, row in passed.iterrows():
        out.append("PASS " + " ".join(str(row[k]) for k in keys))

    def primary(frame):
        return frame[(frame.tier == "momentum") & (frame["mode"] == "main") &
                     (frame["sample"] == "common") & (frame.method == "momentum_1y")]

    main = primary(gates)
    directions = {(x, y) for x in ("FHFA", "Zillow") for y in ("FHFA", "Zillow")}
    if set(zip(main.predictor_source, main.outcome_source)) != directions:
        raise ValueError("Missing direction.")
    out.append("Input>outcome | n rank lift(pp) positive% minSelected% stressN failed gates")
    for src, dst in sorted(directions):
        def pair(frame):
            subset = primary(frame)
            return subset[(subset.predictor_source == src) & (subset.outcome_source == dst)]

        def available(frame, key, expected):
            data = pair(frame)
            data = data[data.evaluation == "available"].set_index(key, verify_integrity=True)
            if not set(expected).issubset(data.index):
                raise ValueError("Incomplete diagnostics.")
            return data

        rows = pair(gates).set_index("evaluation")
        a, b = rows.loc["available"], rows.loc["both_observed"]
        failures = ",".join(k[:-5] for k in failed if not a[k]) or "none"
        stats = numbers(a, "mean_spearman mean_lift positive_lift_pct min_selected_coverage")
        out.append(f"{src}>{dst} | {a.origins} {stats} {a.stress_resolved_origins} {failures}")
        ci = available(intervals, "block", [5, 7, 10])
        win = available(windows, "offset", range(5))
        rate = available(regimes, "regime", ["rising_rates", "falling_rates"])
        out.append("  90% lift bounds (5/7/10) " +
                   " / ".join(numbers(ci.loc[k], "lower90 upper90") for k in (5, 7, 10)) +
                   " | selection width mean/max (5) " +
                   numbers(ci.loc[5], "mean_selection_frequency_width_pp max_selection_frequency_width_pp"))
        valid = win[win.usable_floor]
        out.append(f"  primary windows {win.loc[0,'windows']} usable offsets {len(valid)} " +
                   f"min deletion lift {valid.loo_min.min():.3f} | rising/falling n,lift " +
                   " / ".join(numbers(rate.loc[k], "origins mean_lift") for k in ("rising_rates", "falling_rates")) +
                   " | both observed rank,lift " + numbers(b, "mean_spearman mean_lift"))
    out.append("Fitted controls (exploratory) | source method n vs rule delta lift,rank")
    controls = fits[fits["sample"] == "common"]
    expected = {(src, model) for src in ("FHFA", "Zillow")
                for model in ("raw_g_ols", "local_ols", "local_ridge")}
    if len(controls) != 6 or set(zip(controls.source, controls.method)) != expected:
        raise ValueError("Incomplete fitted controls.")
    for _, r in controls.iterrows():
        out.append(f"{r['mode']} {r.source} {r.method} {r.origins} {r.best_fixed_rule} " +
                   numbers(r, "delta_lift delta_rank"))
    return "\n".join(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        print(brief(args.folder or choose_run(Path(tempfile.gettempdir()))))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise SystemExit(f"No brief ({type(exc).__name__}). Check the completed E04.5 folder or specify it explicitly.")
