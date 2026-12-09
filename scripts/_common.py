import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def read_eval_csv(path: Path, required: list[str], allow_example: bool):
    import pandas as pd

    path = Path(path)
    if path.name.endswith("_EXAMPLE.csv") and not allow_example:
        sys.exit(
            f"{path} is a FORMAT EXAMPLE and must not be used for reported results.\n"
            "Create the real test set (see README) or pass --allow-example for a smoke test."
        )
    if not path.exists():
        sys.exit(f"Test set not found: {path}. See README, 'Evaluation'.")
    with open(path, encoding="utf-8") as f:
        skip = 0
        for line in f:
            if not line.lstrip().startswith("#"):
                break
            skip += 1
    df = pd.read_csv(path, skiprows=skip, dtype=str, keep_default_na=False)
    missing = [c for c in required if c not in df.columns]
    if missing:
        sys.exit(f"{path} is missing columns {missing}; found {list(df.columns)}")
    return df


EXAMPLE_BANNER = (
    "> **WARNING: produced from a *_EXAMPLE.csv format file. These numbers are NOT results "
    "and must not be reported.**\n\n"
)
