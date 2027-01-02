"""Checks that every QUOTE in a spec-extract file is an exact passage (whitespace and line-break hyphens ignored) of the named text file.

Usage: python3 docs/dossiers/check_quotes.py docs/dossiers/specs/<file>.md
Quote lines look like:   QUOTE[<text file name without .txt>]: <passage copied from the file>
"""
import re
import sys
from pathlib import Path

TEXT = Path(__file__).resolve().parents[2] / "literature" / "text"


def norm(s):
    s = s.replace("\u00ad", "")
    s = re.sub(r"-\s*\n\s*", "", s)          # line-break hyphenation
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()


def main(path):
    cache, bad, total = {}, [], 0
    for n, line in enumerate(Path(path).read_text().splitlines(), 1):
        m = re.match(r"\s*(?:[-*>]\s*)?QUOTE\[([^\]]+)\]:\s*(.+)$", line)
        if not m:
            continue
        name, quote = m.groups()
        total += 1
        f = TEXT / f"{name}.txt"
        if not f.exists():
            bad.append((n, f"no text file {name}", quote[:80]))
            continue
        cache.setdefault(name, norm(f.read_text()))
        if norm(quote) not in cache[name]:
            bad.append((n, "not found in text", quote[:100]))
    print(f"{total} quotes, {len(bad)} failed")
    for n, why, q in bad:
        print(f"  line {n}: {why}: {q}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
