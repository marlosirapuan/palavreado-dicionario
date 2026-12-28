#!/usr/bin/env python3
"""Reduces the Wiktionary extracts and the subtitle frequency list to the files in evidence/.

Only needed to refresh the evidence; build_dictionary.py reads the reduced files.

Usage: python3 extract_evidence.py PT.jsonl.gz EN.jsonl.gz pt_br_full.txt
"""
import argparse
import gzip
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from build_dictionary import EVIDENCE, LOWERCASE_WORD, MIN_FREQUENCY

# Names, affixes and symbols are not playable on their own.
IGNORED_KINDS = {"name", "abbrev", "suffix", "prefix", "character", "letter", "symbol"}


def read_extract(path):
    """Portuguese words with a real definition, and (form, lemma) pairs."""
    defined, forms = set(), set()
    with gzip.open(path, "rt", encoding="utf-8") as lines:
        for line in lines:
            entry = json.loads(line)
            word = entry.get("word", "")
            if entry.get("lang_code") != "pt" or not LOWERCASE_WORD.match(word) or entry.get("pos") in IGNORED_KINDS:
                continue
            for sense in entry.get("senses", []):
                lemmas = [f.get("word", "") for f in sense.get("form_of", [])]
                forms.update((word, lemma) for lemma in lemmas if LOWERCASE_WORD.match(lemma))
                if sense.get("glosses") and not lemmas and not sense.get("alt_of") and "form-of" not in sense.get("tags", []):
                    defined.add(word)
    return defined, forms


def write(name, rows):
    (EVIDENCE / name).write_text("".join("\t".join(row) + "\n" for row in sorted(rows)), "utf-8")
    print(f"{name}: {len(rows)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pt", type=Path)
    parser.add_argument("en", type=Path)
    parser.add_argument("frequency", type=Path)
    args = parser.parse_args()
    with ProcessPoolExecutor(2) as pool:
        (pt, pt_forms), (en, en_forms) = pool.map(read_extract, [args.pt, args.en])
    frequency = {}
    for line in args.frequency.read_text("utf-8").splitlines():
        word, _, count = line.partition(" ")
        if LOWERCASE_WORD.match(word) and count.isdigit() and int(count) >= MIN_FREQUENCY:
            frequency[word] = count
    defined = pt | en
    write("definitions.tsv", [(w, ("p" if w in pt else "") + ("e" if w in en else "")) for w in defined])
    write("forms.tsv", [pair for pair in pt_forms | en_forms if pair[0] in frequency and pair[1] in defined])
    write("frequency.tsv", list(frequency.items()))


if __name__ == "__main__":
    main()
