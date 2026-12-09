"""Build the TF-IDF index from data/qa_dataset.csv -> data/index/tfidf_index.json"""
import argparse

from _common import ROOT  # noqa: F401  (sets sys.path)

from wummula.config import load_settings
from wummula.retrieval import build_index, file_sha256, load_qa_dataset, save_index


def main() -> None:
    s = load_settings().retrieval
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset", default=str(s.dataset_path))
    ap.add_argument("--out", default=str(s.index_path))
    args = ap.parse_args()

    pairs = load_qa_dataset(args.dataset, s.columns)
    index = build_index(pairs, dataset_sha256=file_sha256(args.dataset))
    save_index(index, args.out)
    print(f"Indexed {len(pairs)} unique questions, vocabulary {len(index['vocabulary'])} terms -> {args.out}")


if __name__ == "__main__":
    main()
