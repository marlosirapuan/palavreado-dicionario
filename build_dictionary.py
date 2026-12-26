#!/usr/bin/env python3
"""Expands the VERO pt-BR Hunspell dictionary into the game's binary DAWG.

Usage: python3 build_dictionary.py OUTPUT.dawg [--words OUTPUT.txt]

File layout (little-endian uint32):
  magic "PLVD", format version, word count, edge count, then the edges.
Edge bits: 0-4 letter (A=0), 5 end of word, 6 last sibling, 8-31 first child edge.
Edge 0 is a sentinel; the root's children start at edge 1.
"""
import argparse
import re
import struct
import unicodedata
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source"
MIN_LENGTH, MAX_LENGTH = 3, 16
FORMAT_VERSION = 1
# "re-", "des-" and "in-". The other prefixes (anti-, auto-, sub-...) produce
# technically valid but absurd words.
PREFIX_FLAGS = set("ÀÂÄ")
LOWERCASE_WORD = re.compile(r"^[a-zà-öø-ÿ]+$")
PLAYABLE = re.compile(r"^[abcdefghijlmnopqrstuvxz]+$")  # no K, W, Y


def fold(word):
    decomposed = unicodedata.normalize("NFD", word)
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def read_affixes():
    affixes = defaultdict(list)
    for line in (SOURCE / "pt_BR.aff").read_text("utf-8-sig").splitlines():
        parts = line.split()
        if len(parts) < 5 or parts[0] not in ("PFX", "SFX"):
            continue
        kind, flag, strip, add, condition = parts[:5]
        add = add.split("/")[0]
        if kind == "PFX" and flag not in PREFIX_FLAGS:
            continue
        pattern = condition + "$" if kind == "SFX" else "^" + condition
        affixes[flag].append((
            kind,
            "" if strip == "0" else strip,
            "" if add == "0" else add,
            re.compile(pattern),
        ))
    return affixes


def expand(stem, flags, affixes):
    suffixed = {stem}
    for flag in flags:
        for kind, strip, add, condition in affixes.get(flag, ()):
            if kind == "SFX" and stem.endswith(strip) and condition.search(stem):
                suffixed.add(stem[: len(stem) - len(strip)] + add)
    result = set(suffixed)
    for flag in flags:
        for kind, strip, add, condition in affixes.get(flag, ()):
            if kind == "PFX":
                result |= {add + w[len(strip):] for w in suffixed if w.startswith(strip) and condition.search(w)}
    return result


def read_list(name):
    lines = (HERE / name).read_text("utf-8").splitlines()
    return {fold(l.strip().lower()) for l in lines if l.strip() and not l.startswith("#")}


def build_words():
    affixes = read_affixes()
    words = set()
    for line in (SOURCE / "pt_BR.dic").read_text("utf-8-sig").splitlines()[1:]:
        stem, _, flags = line.strip().partition("/")
        # Capitalized entries are proper nouns; dots and hyphens are abbreviations and compounds.
        if not LOWERCASE_WORD.match(stem) or "ý" in flags:
            continue
        for word in expand(stem, flags.split()[0] if flags else "", affixes):
            if not LOWERCASE_WORD.match(word):
                continue
            folded = fold(word)
            if MIN_LENGTH <= len(folded) <= MAX_LENGTH and PLAYABLE.match(folded) and re.search("[aeiou]", folded):
                words.add(folded)
    return sorted((words - read_list("blocklist.txt")) | read_list("allowlist.txt"))


class Node:
    __slots__ = ("children", "end")

    def __init__(self):
        self.children = {}
        self.end = False

    def key(self):
        return (self.end, tuple((c, id(n)) for c, n in self.children.items()))


def build_dawg(words):
    """Incremental minimization for sorted input."""
    root, registry, unchecked, previous = Node(), {}, [], ""

    def minimize(down_to):
        while len(unchecked) > down_to:
            parent, letter, child = unchecked.pop()
            parent.children[letter] = registry.setdefault(child.key(), child)

    for word in words:
        common = 0
        while common < min(len(word), len(previous)) and word[common] == previous[common]:
            common += 1
        minimize(common)
        node = unchecked[-1][2] if unchecked else root
        for letter in word[common:]:
            child = Node()
            node.children[letter] = child
            unchecked.append((node, letter, child))
            node = child
        node.end = True
        previous = word
    minimize(0)
    return root


def serialize(root, word_count):
    offsets, order, next_edge = {}, [], 1
    stack = [root]
    while stack:
        node = stack.pop()
        if id(node) in offsets or not node.children:
            continue
        offsets[id(node)] = next_edge
        next_edge += len(node.children)
        order.append(node)
        stack.extend(node.children.values())
    edges = [0]
    for node in order:
        items = sorted(node.children.items())
        for i, (letter, child) in enumerate(items):
            edge = ord(letter) - ord("a")
            edge |= child.end << 5
            edge |= (i == len(items) - 1) << 6
            edge |= offsets.get(id(child), 0) << 8
            edges.append(edge)
    assert next_edge == len(edges) < 1 << 24
    header = b"PLVD" + struct.pack("<3I", FORMAT_VERSION, word_count, len(edges))
    return header + struct.pack(f"<{len(edges)}I", *edges)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--words", type=Path, help="also write the plain word list")
    args = parser.parse_args()
    words = build_words()
    data = serialize(build_dawg(words), len(words))
    args.output.write_bytes(data)
    if args.words:
        args.words.write_text("\n".join(words) + "\n")
    print(f"{len(words)} words, {len(data) / 1024:.0f} KB -> {args.output}")


if __name__ == "__main__":
    main()
