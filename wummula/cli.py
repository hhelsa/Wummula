"""Terminal chat for testing: python -m wummula.cli"""
from __future__ import annotations

import sys

from .pipeline import Pipeline


def _print_resources(resources) -> None:
    print("\n  --- Obuyambi / Support ---")
    for r in resources:
        warn = "" if r.get("verified") else "  [NOT VERIFIED]"
        print(f"  * {r['name_lg']} / {r['name_en']}: {r['phone']}{warn}")
    print()


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        pipeline = Pipeline.from_settings()
    except Exception as exc:
        print(f"Could not start Wummula: {exc}")
        return 1
    print("Wummula (CLI test). Wandiika mu Luganda. Type /help or /quit.\n")
    history: list[dict[str, str]] = []
    while True:
        try:
            msg = input("Ggwe> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not msg:
            continue
        if msg in ("/quit", "/q", "/exit"):
            return 0
        if msg == "/help":
            print("Type a message in Luganda. /resources shows support contacts. /quit exits.\n")
            continue
        if msg == "/resources":
            _print_resources(pipeline.resources)
            continue
        result = pipeline.respond(msg, history)
        if result.disclaimer:
            print(f"\n  ({result.disclaimer['lg'].strip()} / {result.disclaimer['en'].strip()})")
        print(f"\nWummula> {result.reply}\n")
        if result.crisis or result.resources:
            _print_resources(result.resources)
        history += [{"role": "user", "content": msg}, {"role": "assistant", "content": result.reply}]


if __name__ == "__main__":
    raise SystemExit(main())
