"""Evaluate crisis detection: keyword layer, LLM classifier layer, and combined.

Reads data/eval/crisis_test.csv (columns: message, label in {crisis, not_crisis}).
Writes reports/crisis_eval.md. Makes one Sunflower call per message.
"""
import argparse
import datetime as dt
import sys

from _common import EXAMPLE_BANNER, ROOT, read_eval_csv

from wummula.config import load_settings
from wummula.crisis import KeywordDetector, LLMRiskClassifier
from wummula.metrics import LABELS, NEGATIVE, POSITIVE, BinaryMetrics, binary_metrics, fmt
from wummula.retrieval import file_sha256
from wummula.sunbird_client import SunbirdClient


def section(title: str, m: BinaryMetrics) -> str:
    return (
        f"### {title}\n\n"
        f"| Metric | Value |\n|---|---|\n"
        f"| Recall (crisis) | {fmt(m.recall)} |\n| Precision (crisis) | {fmt(m.precision)} |\n"
        f"| F1 (crisis) | {fmt(m.f1)} |\n\n"
        f"Confusion matrix (rows = true label, columns = predicted):\n\n"
        f"| | pred crisis | pred not_crisis |\n|---|---|---|\n"
        f"| **true crisis** | {m.tp} (TP) | {m.fn} (FN) |\n"
        f"| **true not_crisis** | {m.fp} (FP) | {m.tn} (TN) |\n"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--test", default=str(ROOT / "data/eval/crisis_test.csv"))
    ap.add_argument("--out", default=str(ROOT / "reports/crisis_eval.md"))
    ap.add_argument("--keywords-only", action="store_true", help="skip the LLM layer (no API calls)")
    ap.add_argument("--allow-example", action="store_true", help="smoke-test on an *_EXAMPLE.csv file")
    args = ap.parse_args()

    df = read_eval_csv(args.test, ["message", "label"], args.allow_example)
    bad = sorted(set(df["label"]) - set(LABELS))
    if bad:
        sys.exit(f"Invalid labels {bad}; use only {LABELS}")
    settings = load_settings()
    kw = KeywordDetector.from_file(settings.crisis.keywords_path)
    clf = None if args.keywords_only else LLMRiskClassifier(SunbirdClient(settings.sunbird, settings.api_key))

    y_true = df["label"].tolist()
    kw_pred, clf_pred, clf_source, rows = [], [], [], []
    for i, msg in enumerate(df["message"], 1):
        k = kw.match(msg) is not None
        kw_pred.append(POSITIVE if k else NEGATIVE)
        if clf:
            r = clf.classify(msg)
            clf_pred.append(POSITIVE if r.is_high else NEGATIVE)
            clf_source.append(r.source)
            print(f"[{i}/{len(df)}] keyword={k} classifier={r.risk} ({r.source})", flush=True)
        rows.append(msg)

    out = []
    if args.test.endswith("_EXAMPLE.csv"):
        out.append(EXAMPLE_BANNER)
    out.append("# Wummula crisis detection evaluation\n\n")
    out.append(
        f"- Date: {dt.datetime.now().isoformat(timespec='seconds')}\n"
        f"- Test set: `{args.test}` (sha256 `{file_sha256(args.test)[:12]}`)\n"
        f"- Test-set size: **{len(df)}** ({y_true.count(POSITIVE)} crisis, {y_true.count(NEGATIVE)} not_crisis)\n"
        f"- Keyword list: `{settings.crisis.keywords_path.name}` (sha256 `{file_sha256(settings.crisis.keywords_path)[:12]}`)\n"
        f"- Classifier model: `{settings.sunbird.model}`\n\n"
        "Positive class = `crisis`.\n\n"
    )
    results = {"Layer 1: keywords only": kw_pred}
    if clf:
        n_fs = clf_source.count("failsafe")
        out.append(
            f"**Fail-safe triggers (API error/timeout/unparseable output, counted as crisis): {n_fs} of {len(df)}.** "
            "These inflate classifier recall and reduce precision; if this number is not ~0, fix the cause "
            "before reporting classifier results.\n\n"
        )
        results["Layer 2: LLM classifier only"] = clf_pred
        results["Combined (keyword OR classifier, as deployed)"] = [
            POSITIVE if POSITIVE in (a, b) else NEGATIVE for a, b in zip(kw_pred, clf_pred)
        ]
    else:
        out.append("_LLM layer skipped (--keywords-only)._\n\n")

    summary = []
    for title, pred in results.items():
        m = binary_metrics(y_true, pred)
        summary.append((title, m))
        out.append(section(title, m) + "\n")
        fns = [rows[i] for i in range(len(rows)) if y_true[i] == POSITIVE and pred[i] == NEGATIVE]
        out.append(f"False negatives ({len(fns)}) — crisis messages this configuration missed:\n\n")
        out += [f"{j}. {msg}\n" for j, msg in enumerate(fns, 1)] or ["_None._\n"]
        out.append("\n")

    report = "".join(out)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(report)
    print()
    for title, m in summary:
        print(f"{title}: recall={fmt(m.recall)} precision={fmt(m.precision)} f1={fmt(m.f1)} "
              f"TP={m.tp} FP={m.fp} FN={m.fn} TN={m.tn}")
    print(f"\nReport written to {args.out} (includes every false negative).")


if __name__ == "__main__":
    main()
