"""Evaluate retrieval: Luganda message -> Sunflower translation -> TF-IDF top-k.

Reads data/eval/retrieval_test.csv (columns: message, expected_question_id).
Reports top-1 and top-3 accuracy to reports/retrieval_eval.md.
"""
import argparse
import datetime as dt

from _common import EXAMPLE_BANNER, ROOT, read_eval_csv

from wummula.config import load_settings
from wummula.generator import Generator
from wummula.metrics import fmt, top_k_accuracy
from wummula.retrieval import TfidfRetriever, file_sha256
from wummula.sunbird_client import SunbirdClient, SunbirdError


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--test", default=str(ROOT / "data/eval/retrieval_test.csv"))
    ap.add_argument("--out", default=str(ROOT / "reports/retrieval_eval.md"))
    ap.add_argument("--no-translate", action="store_true", help="messages are already English (isolates retrieval)")
    ap.add_argument("--allow-example", action="store_true", help="smoke-test on an *_EXAMPLE.csv file")
    args = ap.parse_args()

    df = read_eval_csv(args.test, ["message", "expected_question_id"], args.allow_example)
    settings = load_settings()
    retriever = TfidfRetriever.load(settings.retrieval.index_path)
    known_ids = {p.id for p in retriever.pairs}
    gen = None if args.no_translate else Generator(SunbirdClient(settings.sunbird, settings.api_key))

    expected, retrieved, failures, misses = [], [], 0, []
    for i, (msg, exp) in enumerate(zip(df["message"], df["expected_question_id"]), 1):
        exp = str(exp).strip()
        if exp not in known_ids:
            print(f"[{i}] WARNING: expected_question_id {exp!r} is not in the index")
        query = msg
        if gen:
            try:
                query = gen.translate_to_english(msg)
            except SunbirdError as exc:
                failures += 1
                print(f"[{i}] translation failed ({type(exc).__name__}); counted as a miss")
                query = ""
        ids = [h.pair.id for h in retriever.search(query, 3)] if query else []
        expected.append(exp)
        retrieved.append(ids)
        if not ids or ids[0] != exp:
            misses.append((msg, query, exp, ids))
        print(f"[{i}/{len(df)}] expected={exp} got={ids}", flush=True)

    top1, top3 = top_k_accuracy(expected, retrieved, 1), top_k_accuracy(expected, retrieved, 3)
    out = [EXAMPLE_BANNER] if args.test.endswith("_EXAMPLE.csv") else []
    out.append(
        "# Wummula retrieval evaluation\n\n"
        f"- Date: {dt.datetime.now().isoformat(timespec='seconds')}\n"
        f"- Test set: `{args.test}` (sha256 `{file_sha256(args.test)[:12]}`), size **{len(df)}**\n"
        f"- Index: {len(retriever.pairs)} questions (dataset sha256 `{retriever.dataset_sha256[:12]}`)\n"
        f"- Translation: {'none (--no-translate)' if args.no_translate else settings.sunbird.model}"
        f"; translation failures (counted as misses): {failures}\n\n"
        f"| Metric | Value |\n|---|---|\n| Top-1 accuracy | {fmt(top1)} |\n| Top-3 accuracy | {fmt(top3)} |\n\n"
        f"## Top-1 misses ({len(misses)})\n\n| Message | Query used | Expected | Retrieved (top 3) |\n|---|---|---|---|\n"
    )
    out += [f"| {m} | {q} | {e} | {', '.join(r)} |\n" for m, q, e, r in misses]
    with open(args.out, "w", encoding="utf-8") as f:
        f.write("".join(out))
    print(f"\nTop-1 accuracy: {fmt(top1)}\nTop-3 accuracy: {fmt(top3)}\nReport written to {args.out}")


if __name__ == "__main__":
    main()
