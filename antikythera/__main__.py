"""Offline CLI. Run python -m antikythera --help."""

import argparse
import csv
import json
from pathlib import Path

from .evidence import CALIBRATION, load_readings
from .eym import MONTHS, Hypothesis, generate
from .gears import check_gears
from .solver import analyze, solve


def parser():
    cli = argparse.ArgumentParser(
        prog="python -m antikythera",
        description="Test conditional reconstructions of the eclipse dials (offline).",
    )
    commands = cli.add_subparsers(dest="command", required=True)
    run = commands.add_parser("analyze", help="test one EYM and gear hypothesis")
    run.add_argument("--descending", type=int, default=66, help="D in 0..445 (default 66)")
    run.add_argument("--solar-south", type=int, default=7, help="limit in 0..20 (default 7)")
    run.add_argument("--keep-consecutive", action="store_true", help="retain both lunar candidates")
    run.add_argument(
        "--months",
        nargs="+",
        type=int,
        default=[78, 149],
        help="highlight months in 1..223 (all 223 are always tested)",
    )
    run.add_argument("--holdout", type=Path, help="separate declared reading set in JSON")
    run.add_argument("--csv", type=Path, help="write all predictions to a new CSV")
    grid = commands.add_parser("solve", help="compare 1,784 models using only calibration")
    gears = commands.add_parser("gears", help="test exact gear products and cycle targets")
    for command in (run, gears):
        command.add_argument("--m3", type=int, default=27, help="assumed m3 teeth (default 27)")
    for command in (run, grid, gears):
        command.add_argument("--json", action="store_true", help="print machine-readable JSON")
        command.add_argument("--report", type=Path, help="save the JSON report to a new file")
    return cli


def write_csv(path, model):
    with path.open("x", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "month",
                "full_eyu",
                "full_node",
                "full_offset",
                "full_north",
                "new_eyu",
                "new_node",
                "new_offset",
                "new_north",
                "lunar_candidate",
                "lunar_suppressed",
                "lunar",
                "solar",
                "predicted_glyph",
            ]
        )
        for m in generate(model):
            writer.writerow(
                [
                    m.number,
                    m.full.eyu,
                    m.full.node,
                    m.full.offset,
                    m.full.north,
                    m.new.eyu,
                    m.new.node,
                    m.new.offset,
                    m.new.north,
                    int(m.candidate),
                    int(m.suppressed),
                    int(m.lunar),
                    int(m.solar),
                    m.glyph,
                ]
            )


def model_label(model):
    rule = "suppress second" if model["suppress_second"] else "keep both"
    return (
        f"D={model['descending']} A={model['ascending']} "
        f"solar north={model['north_limit']} south={model['south_limit']} "
        f"lunar={model['lunar_limit']} ({rule})"
    )


def show_gears(gears):
    print(f"Reconstructed gear magnitudes (F06), assumed m3={gears['hypothetical_m3']}")
    for row in gears["checks"]:
        state = "match" if row["match"] else "MISMATCH"
        print(f"  {row['id']}  {row['actual']}  expected {row['expected']}  {state}")


def show_grid(report):
    print(report["scope"])
    print(f"Tested {report['tested']} hypotheses")
    print(f"  Match the three published totals alone   {report['matching_totals_alone']}")
    print(
        f"  Fit observed readings alone              {report['compatible_with_observations_alone']}"
    )
    print(
        f"  Match totals and observed readings       {report['matching_totals_and_observations']}"
    )
    print(f"  Match all calibration checks             {len(report['matching_all_calibration'])}")
    for model in report["matching_all_calibration"]:
        print(f"    {model_label(model)}")
    print("Predictions among the fits to totals and observed readings")
    print("    D    A    South    Suppress    M78      M149")
    for row in report["predictions_before_month_checks"]:
        m = row["hypothesis"]
        print(
            f"  {m['descending']:3}  {m['ascending']:3}    {m['south_limit']:3}      "
            f"{str(m['suppress_second']):8}    {row['month_78']:7}  {row['month_149']}"
        )
    for control in report["controls"]:
        print(f"Control  {model_label(control['hypothesis'])}")
        error = control["first_reproduction_failure"]
        if error:
            print(f"  {error['id']}  {error['actual']}  expected {error['expected']}")
        print("  Observed conflicts  " + (", ".join(control["observed_conflicts"]) or "none"))
    print("This finite comparison has no independent validation or historical uniqueness claim.")


def show_analysis(report):
    print(f"Eclipse Year Model   {model_label(report['hypothesis'])}")
    c = report["counts"]
    print(
        f"{c['months']} mean months   {c['glyphs']} glyph months   "
        f"{c['lunar']} lunar   {c['solar']} solar   {c['both']} both"
    )
    print(f"{c['lunar_only']} lunar only   {c['solar_only']} solar only   {c['none']} neither")
    suppressed = ", ".join(map(str, report["suppressed_months"])) or "none"
    print(f"{c['lunar_candidates']} lunar candidates   suppressed months  {suppressed}")
    for row in report["selected"]:
        fm, nm = row["full"], row["new"]
        print(
            f"  Month {row['number']:3}   full {fm['eyu']:3}   new {nm['eyu']:3}   "
            f"solar distance {nm['north']:+4} EYu (north +)   {row['glyph']}"
        )
    paper = report["reproduction"]
    print(f"F14 model reproduction   {len(paper['failures'])} failures in {paper['checks']} checks")
    for error in paper["failures"]:
        print(
            f"  {error['id']}  expected {error['expected']}  got {error['actual']}  ({error['source']})"
        )
    for key in ("calibration", "holdout"):
        evidence = report[key]
        print(
            f"{key.capitalize()} readings   {evidence['verdict']}   {evidence['tested']} tested   "
            f"{evidence['skipped']} skipped   {evidence['counterexamples']} counterexamples"
        )
        for row in evidence["readings"]:
            if row["outcome"] == "counterexample":
                print(
                    f"  {row['id']}  month {row['month']} {row['kind']}  "
                    f"observed {row['value']}  predicted {row['predicted']}  ({row['locator']})"
                )
    show_gears(report["gears"])


def main(argv=None):
    cli = parser()
    args = cli.parse_args(argv)
    try:
        if args.report and args.report.exists():
            raise ValueError(f"report already exists: {args.report}")
        if (
            args.report
            and getattr(args, "csv", None)
            and args.csv.resolve() == args.report.resolve()
        ):
            raise ValueError("choose different CSV and report paths")
        if args.command == "gears":
            report = check_gears(args.m3)
            failed = any(not c["match"] for c in report["checks"])
            display = show_gears
        elif args.command == "solve":
            report = solve(load_readings(CALIBRATION))
            failed = not report["matching_all_calibration"]
            display = show_grid
        else:
            if any(not 1 <= n <= MONTHS for n in args.months):
                raise ValueError("highlighted months must be in 1..223")
            model = Hypothesis(args.descending, args.solar_south, not args.keep_consecutive)
            calibration = load_readings(CALIBRATION)
            holdout = load_readings(args.holdout, calibration=calibration) if args.holdout else None
            report = analyze(model, calibration, holdout, months=args.months, m3=args.m3)
            failed = (
                bool(report["reproduction"]["failures"])
                or report["calibration"]["counterexamples"] > 0
                or report["holdout"]["counterexamples"] > 0
                or any(not c["match"] for c in report["gears"]["checks"])
            )
            display = show_analysis
            if args.csv:
                write_csv(args.csv, model)
        rendered = json.dumps(report, indent=2, sort_keys=True)
        if args.report:
            with args.report.open("x", encoding="utf-8", newline="\n") as out:
                out.write(rendered + "\n")
        if args.json:
            print(rendered)
        else:
            display(report)
        return int(failed)
    except (OSError, ValueError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
