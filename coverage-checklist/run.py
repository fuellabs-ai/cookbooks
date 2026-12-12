"""Run from the extracted cookbook folder."""

import argparse
from pathlib import Path
from retrieval import evaluate, rank, read


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--claim", default="H05", help="H01–H20 or A01–A20")
    parser.add_argument("--notes", type=Path, help="One loss per line")
    parser.add_argument(
        "--policy", type=Path, help="One section per line, ID | heading | text"
    )
    parser.add_argument(
        "--test", action="store_true", help="Reproduce retrieval scores"
    )
    args = parser.parse_args()
    if args.test:
        _, m = evaluate("TEST")
        for name in ("embed", "bm25"):
            print(
                name, "Hit@3", m[name]["hit3"], "Hit@1", m[name]["hit1"], "of", m["n"]
            )
        return
    if args.notes or args.policy:
        if not (args.notes and args.policy):
            parser.error("Supply both --notes and --policy.")
        notes = [s.strip() for s in args.notes.read_text().splitlines() if s.strip()]
        sections = []
        for n, line in enumerate(args.policy.read_text().splitlines(), 1):
            if not line.strip():
                continue
            fields = [s.strip() for s in line.split("|", 2)]
            if len(fields) != 3 or not all(fields):
                parser.error(f"Check policy line {n}. Expected ID | heading | text.")
            sections.append(dict(zip(("id", "head", "text"), fields)))
    else:
        claim = next((c for c in read("claims") if c["id"] == args.claim), None)
        if not claim:
            parser.error("Use H01–H20 or A01–A20.")
        notes = [q["text"] for q in claim["perils"]]
        sections = read("policies")[claim["policy"]]
    index = {s["id"]: s for s in sections}
    if not notes or not sections or len(index) != len(sections):
        parser.error("Provide losses and sections with unique IDs.")
    for note, row in zip(notes, rank(sections, notes)):
        print(note)
        for i in row["embed"]:
            print(i, index[i]["head"])
            print(index[i]["text"])
        print("[ ] Human sign-off after full policy review\n")


if __name__ == "__main__":
    main()
