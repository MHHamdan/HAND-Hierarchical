#!/usr/bin/env python3
"""Mechanical claim-language sweep over the release documents.

  python release/tools/claim_language_check.py release/

A Hugging Face model card is a public claim surface and is bound by the same rules as the
manuscript. The forbidden list below is fixed in this file; it corresponds to sections
1.4-1.5 and `..._V2_2.md` section 5.1, plus two words this release adds:

  foundation model  out of scope for this project
  universal         an unbounded quantifier that no finite set of corpora licenses

Exit code 1 if any hit survives. The check is deliberately dumb: it flags candidate
sentences and a human reads them. It does not try to decide what is a "claim sentence",
because that judgement is exactly what a reviewer will make and a regex will not.

Two escapes, both explicit and both auditable:
  * a line containing `<!-- claim-ok: reason -->` is skipped, and the reason is printed
  * quoted forbidden vocabulary inside a block quote reporting someone else's wording is
    still flagged; rewrite it rather than suppressing it
"""
import argparse
import os
import re
import sys

# Each entry: (pattern, why). Patterns are case-insensitive and word-bounded.
# Each entry: (pattern, why). Patterns are case-insensitive.
#
# The patterns are narrowed to the SHAPES that carry a claim, not to bare words. "only" in
# "READ 2016 only" is a scope restriction and flagging it teaches people to ignore the tool;
# "the only system that" is the priority claim V2_1 s1.4 forbids. The cost of narrowing is
# that a novel phrasing slips through, which is why the rule is "a human reads the card",
# and this is a tripwire, not the review.
FORBIDDEN = [
    (r"\bthe first\b|\bfirst (?:to|system|model|method|work|architecture|approach)\b",
     "priority claim (V2_1 s1.4)"),
    (r"\bthe only\b|\bonly (?:system|model|method|work|architecture|approach) (?:to|that|which)\b",
     "priority claim (V2_1 s1.4)"),
    (r"\bunprecedented\b", "V2_1 s1.4"),
    (r"\bstate[- ]of[- ]the[- ]art\b", "V2_1 s1.4"),
    (r"\bSOTA\b", "state-of-the-art by another name"),
    (r"\b(?:the|our|its) best\b|\bbest[- ](?:in[-]class|performing|known)\b", "V2_1 s1.4"),
    (r"\bsuperior\b", "V2_1 s1.4"),
    (r"\bestablish\w*\s+(?:a\s+)?new\s+benchmark", "V2_1 s1.5"),
    (r"\boutperform\w*", "V2_1 s1.5"),
    (r"\ba new architecture\b", "V2_1 s1.5 - and it would be false: this IS DAN's architecture"),
    (r"\ba novel encoder\b", "V2_1 s1.5 - and it would be false"),
    (r"\bnovel\b", "check: 'novel' shades into a priority claim"),
    (r"\bbetter than\b", "V2_1 s1.5"),
    (r"\bmore efficient than\b", "V2_1 s1.5"),
    (r"\bfoundation model\b", "reserved to the sibling project; no HAND artefact supports it"),
    (r"\buniversal\w*", "unbounded quantifier; no finite corpus set licenses it"),
    (r"\bmatch(?:es|ing|ed)? DAN\b|\bmatch(?:es)? DAN's\b|\bon (?:a )?par with DAN\b",
     "the gap is inside the seed spread: say indistinguishable"),
    (r"\bbeats?\b(?! )|\bbeats\s+(?:DAN|the)\b", "ranking claim"),
    (r"\bhandwriting-recognition\b(?!` is (?:still )?not)",
     "not a Hugging Face pipeline task; no artefact supports it"),
    (r"0\.3\s*pp", "the 0.3 pp noise floor is SUPERSEDED by 0.887 pp test / 0.122 pp valid"),
    (r"\b5\.6(?:0)?\s*M\b|\b5,600,000\b", "the 5.60 M parameter figure has no artefact"),
    (r"^\s*model-index\s*:", "a leaderboard block is a ranking claim by construction"),
]

# Verbatim third-party licence texts are not a claim surface and must NOT be reworded to
# satisfy this tool: CeCILL-C Art. 6.4(2) requires reproducing the notices IDENTICALLY.
SKIP_PATHS = ("licenses/",)

SKIP_DIRS = {".git", "__pycache__", "node_modules"}
EXTS = {".md", ".markdown", ".txt", ".yaml", ".yml"}


def check_file(path):
    hits = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f, 1):
            ok = re.search(r"<!--\s*claim-ok:\s*(.*?)\s*-->", line)
            for pat, why in FORBIDDEN:
                for m in re.finditer(pat, line, flags=re.IGNORECASE):
                    hits.append((i, m.group(0), why, line.rstrip(),
                                 ok.group(1) if ok else None))
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--quiet-allowed", action="store_true",
                    help="do not print lines carrying an explicit claim-ok waiver")
    ap.add_argument("--include-licenses", action="store_true",
                    help="also scan licenses/ - verbatim licence text, which must never be "
                         "reworded to satisfy this tool (CeCILL-C Art. 6.4(2))")
    a = ap.parse_args()

    files = []
    for p in a.paths:
        if os.path.isfile(p):
            files.append(p)
            continue
        for root, dirs, names in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for n in sorted(names):
                if os.path.splitext(n)[1].lower() in EXTS:
                    files.append(os.path.join(root, n))

    n_fail = n_waived = 0
    n_skipped = []
    for path in sorted(set(files)):
        if os.path.basename(path) == os.path.basename(__file__):
            continue
        rel = os.path.relpath(path, os.path.commonpath([path] + a.paths)
                              if len(a.paths) > 1 else a.paths[0])
        if not a.include_licenses and any(p in path.replace(os.sep, "/")
                                          for p in SKIP_PATHS):
            n_skipped.append(path)
            continue
        for ln, word, why, text, waiver in check_file(path):
            if waiver:
                n_waived += 1
                if not a.quiet_allowed:
                    print("WAIVED %s:%d  %-22s  %s" % (path, ln, repr(word), waiver))
                continue
            n_fail += 1
            print("HIT    %s:%d  %-22s  %s" % (path, ln, repr(word), why))
            print("       %s" % text.strip()[:160])

    print("-" * 78)
    print("%d hit(s), %d waived, %d file(s) scanned, %d licence file(s) skipped"
          % (n_fail, n_waived, len(set(files)) - len(n_skipped), len(n_skipped)))
    if n_fail:
        print("This checker flags CANDIDATES. Read each one. Rewrite, or add")
        print("  <!-- claim-ok: why this is not a claim sentence -->")
        print("on the line, which records the judgement instead of hiding it.")
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
