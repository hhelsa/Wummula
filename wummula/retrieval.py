"""Retrieval over the English Q&A dataset.

`Retriever` is the interface the pipeline depends on, so TF-IDF can later be
swapped for multilingual embeddings.

The TF-IDF index is built offline with scikit-learn (scripts/build_index.py)
and saved as JSON. At runtime `TfidfRetriever` scores queries in pure Python
(no scikit-learn/numpy), which keeps the Vercel function small. A test checks
that its scores match scikit-learn's.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

TOKEN_PATTERN = r"(?u)\b\w\w+\b"  # scikit-learn's default
_TOKEN_RE = re.compile(TOKEN_PATTERN)
INDEX_VERSION = 1
VECTORIZER_PARAMS = {"ngram_range": (1, 2), "sublinear_tf": True, "stop_words": "english"}


@dataclass(frozen=True)
class QAPair:
    id: str
    question: str
    answer: str


@dataclass(frozen=True)
class Hit:
    pair: QAPair
    score: float


class Retriever(Protocol):
    def search(self, query: str, k: int = 3) -> list[Hit]: ...


class IndexMissingError(FileNotFoundError):
    pass


class TfidfRetriever:
    def __init__(self, index: dict[str, Any]):
        if index.get("version") != INDEX_VERSION:
            raise ValueError("Index version mismatch: rebuild with `python scripts/build_index.py`.")
        self.vocabulary: dict[str, int] = index["vocabulary"]
        self.idf: list[float] = index["idf"]
        self.stop_words: set[str] = set(index["stop_words"])
        self.dataset_sha256: str = index.get("dataset_sha256", "")
        self.pairs = [QAPair(d["id"], d["question"], d["answer"]) for d in index["docs"]]
        self._postings: dict[int, list[tuple[int, float]]] = defaultdict(list)
        for doc_i, d in enumerate(index["docs"]):
            for term_i, w in d["vec"]:
                self._postings[term_i].append((doc_i, w))

    @classmethod
    def load(cls, path: Path) -> "TfidfRetriever":
        if not Path(path).exists():
            raise IndexMissingError(
                f"No retrieval index at {path}. Put your dataset at data/qa_dataset.csv and run "
                "`python scripts/build_index.py`."
            )
        with open(path, encoding="utf-8") as f:
            return cls(json.load(f))

    def _analyse(self, text: str) -> list[str]:
        tokens = [t for t in _TOKEN_RE.findall(text.lower()) if t not in self.stop_words]
        return tokens + [f"{a} {b}" for a, b in zip(tokens, tokens[1:])]

    def vectorise(self, text: str) -> dict[int, float]:
        counts = Counter(t for t in self._analyse(text) if t in self.vocabulary)
        vec = {self.vocabulary[t]: (1.0 + math.log(c)) * self.idf[self.vocabulary[t]] for t, c in counts.items()}
        norm = math.sqrt(sum(w * w for w in vec.values()))
        return {i: w / norm for i, w in vec.items()} if norm else {}

    def search(self, query: str, k: int = 3) -> list[Hit]:
        qvec = self.vectorise(query)
        scores: dict[int, float] = defaultdict(float)
        for term_i, qw in qvec.items():
            for doc_i, dw in self._postings.get(term_i, ()):
                scores[doc_i] += qw * dw
        ranked = sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:k]
        return [Hit(self.pairs[i], s) for i, s in ranked]


# ---------------------------------------------------------------------------
# Offline: dataset loading and index building (needs pandas + scikit-learn)
# ---------------------------------------------------------------------------

def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_qa_dataset(path: Path, columns: dict[str, Any]) -> list[QAPair]:
    """Load the CSV into one QAPair per unique question.

    Column names come from config (defaults match CounselChat). If the id
    column is missing, the 0-based row number (after de-duplication) is used.
    """
    import pandas as pd

    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {path}. Download the CounselChat CSV and save it there "
            "(see README, 'Add the dataset')."
        )
    df = pd.read_csv(path)
    q_cols = columns.get("question", "question")
    q_cols = [q_cols] if isinstance(q_cols, str) else list(q_cols)
    a_col = columns.get("answer", "answer")
    id_col = columns.get("id")
    rank_col = columns.get("rank_by")
    missing = [c for c in q_cols + [a_col] if c not in df.columns]
    if missing:
        raise ValueError(
            f"Columns {missing} not in dataset (found {list(df.columns)}). "
            "Set retrieval.columns in config/settings.yaml."
        )
    df = df.copy()
    df["_q"] = df[q_cols].fillna("").astype(str).agg(" ".join, axis=1).str.strip()
    df["_a"] = df[a_col].fillna("").astype(str).str.strip()
    df = df[(df["_q"] != "") & (df["_a"] != "")]
    has_id = bool(id_col) and id_col in df.columns
    if rank_col and rank_col in df.columns:
        df = df.sort_values(rank_col, ascending=False, kind="stable")
    df = df.drop_duplicates(subset=[id_col] if has_id else ["_q"], keep="first")
    if has_id:
        df = df.sort_values(id_col, kind="stable")
    df = df.reset_index(drop=True)
    ids = df[id_col].astype(str).tolist() if has_id else [str(i) for i in range(len(df))]
    return [QAPair(i, q, a) for i, q, a in zip(ids, df["_q"], df["_a"])]


def build_index(pairs: list[QAPair], dataset_sha256: str = "", answer_chars: int = 2000) -> dict[str, Any]:
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer

    vec = TfidfVectorizer(token_pattern=TOKEN_PATTERN, **VECTORIZER_PARAMS)
    matrix = vec.fit_transform([p.question for p in pairs]).tocsr()
    docs = []
    for i, p in enumerate(pairs):
        row = matrix.getrow(i)
        docs.append({
            "id": p.id,
            "question": p.question,
            "answer": p.answer[:answer_chars],
            "vec": [[int(j), round(float(w), 7)] for j, w in zip(row.indices, row.data)],
        })
    return {
        "version": INDEX_VERSION,
        "dataset_sha256": dataset_sha256,
        "params": {**VECTORIZER_PARAMS, "token_pattern": TOKEN_PATTERN},
        "stop_words": sorted(ENGLISH_STOP_WORDS),
        "vocabulary": {t: int(i) for t, i in vec.vocabulary_.items()},
        "idf": [round(float(x), 7) for x in vec.idf_],
        "docs": docs,
    }


def save_index(index: dict[str, Any], path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, separators=(",", ":"))
