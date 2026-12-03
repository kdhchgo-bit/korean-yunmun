#!/usr/bin/env python3
"""
Deterministic verification gate for the korean-yunmun skill.
Checks:
  - HB-1: Zero middle-dot (·) enumeration
  - HB-2: Zero "~가 아닌 ~" / "~가 아니라 ~" / "Not X, but Y" constructions
  - P0:   Character change rate (WARN > 30%, ABORT >= 50%)
  - S1:   High-confidence Korean & English AI-slop tells (em-dash, double passive, stock closers)
  - Mood: Basic preservation check for obligation/hedging markers
"""

import argparse
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

MIDDLE_DOT_ENUM_RE = re.compile(r"[가-힣A-Za-z0-9]\s*[·ㆍ•]\s*[가-힣A-Za-z0-9]")

NOT_X_BUT_Y_PATTERNS = [
    re.compile(r"(?:단순한|단순히)?\s*[^\n,.!?]{1,40}(?:이|가)\s*아닌\s+[^\n,.!?]{1,40}"),
    re.compile(r"(?:단순한|단순히)?\s*[^\n,.!?]{1,40}(?:이|가)\s*아니라\s+[^\n,.!?]{1,40}"),
    re.compile(r"[^\n,.!?]{1,30}라기보다(?:는)?\s+[^\n,.!?]{1,30}"),
    re.compile(r"것이\s*아니라"),
    re.compile(r"\b(?:it'?s\s+)?not\s+(?:just|only|merely)?\s*[^.!?\n]{1,60},?\s+(?:but|it'?s)\s+", re.IGNORECASE),
]

S1_TELL_PATTERNS = {
    "em_dash": re.compile(r"—| -- "),
    "double_passive": re.compile(r"되어지[고며는다졌]|지게\s*된다|보여진[다]"),
    "ko_in_terms_of": re.compile(r"에\s*있어서|에\s*있어\s"),
    "ko_stock_closer": re.compile(r"결론적으로|요약하자면|요약하면|시사하는\s*바가\s*크|라고\s*할\s*수\s*있"),
    "chatbot_residue": re.compile(r"도움이\s*되셨|I hope this helps|Let me know if you have|Great question!", re.IGNORECASE),
    "en_staged_opener": re.compile(r"\b(?:Let'?s dive in|Here'?s the thing|Read that again\.|Let that sink in\.)", re.IGNORECASE),
}

OBLIGATION_RE = re.compile(r"해야\s*한다|해야\s*합니다|할\s*필요가\s*있다")
HEDGING_RE = re.compile(r"일\s*수\s*있다|로\s*보인다|가능성이\s*있다|할\s*수도\s*있다")


def normalize(text: str) -> str:
    return unicodedata.normalize("NFC", text).strip()


def compute_change_rate(before: str, after: str) -> float:
    if not before:
        return 0.0
    ratio = difflib.SequenceMatcher(None, before, after).ratio()
    return round((1.0 - ratio) * 100.0, 2)


def find_matches(pattern: re.Pattern, text: str) -> list[str]:
    return [m.group(0).strip() for m in pattern.finditer(text)]


def verify(before: str, after: str) -> dict:
    before_n = normalize(before)
    after_n = normalize(after)

    change_rate = compute_change_rate(before_n, after_n)
    middle_dots = find_matches(MIDDLE_DOT_ENUM_RE, after_n)

    not_x_but_y = []
    for pat in NOT_X_BUT_Y_PATTERNS:
        not_x_but_y.extend(find_matches(pat, after_n))

    s1_hits = {}
    for name, pat in S1_TELL_PATTERNS.items():
        hits = find_matches(pat, after_n)
        if hits:
            s1_hits[name] = hits

    warnings = []
    failures = []

    if middle_dots:
        failures.append(f"HB-1 VIOLATION: middle-dot enumeration found ({len(middle_dots)} hits)")
    if not_x_but_y:
        failures.append(f"HB-2 VIOLATION: '~가 아닌/~가 아니라/Not X but Y' found ({len(not_x_but_y)} hits)")

    if change_rate >= 50.0:
        failures.append(f"P0 ABORT: change_rate {change_rate}% >= 50% (over-polishing)")
    elif change_rate > 30.0:
        warnings.append(f"P0 WARN: change_rate {change_rate}% > 30%")

    if s1_hits:
        warnings.append(f"S1 TELLS REMAINING: {', '.join(s1_hits.keys())}")

    before_ob = len(OBLIGATION_RE.findall(before_n))
    after_ob = len(OBLIGATION_RE.findall(after_n))
    if before_ob > 0 and after_ob == 0:
        warnings.append("MOOD WARN: obligation markers ('~해야 한다') disappeared completely")

    before_hd = len(HEDGING_RE.findall(before_n))
    after_hd = len(HEDGING_RE.findall(after_n))
    if before_hd > 0 and after_hd == 0:
        warnings.append("MOOD WARN: hedging markers ('~일 수 있다/~로 보인다') disappeared completely")

    if failures:
        status = "FAIL"
        exit_code = 2
    elif warnings:
        status = "WARN"
        exit_code = 1
    else:
        status = "PASS"
        exit_code = 0

    return {
        "status": status,
        "exit_code": exit_code,
        "change_rate_pct": change_rate,
        "hb1_middle_dot_hits": middle_dots,
        "hb2_not_x_but_y_hits": not_x_but_y,
        "s1_hits": s1_hits,
        "warnings": warnings,
        "failures": failures,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify korean-yunmun output against hard bans and gates.")
    parser.add_argument("--before", required=True, help="Path to original text file")
    parser.add_argument("--after", required=True, help="Path to edited text file")
    args = parser.parse_args()

    before_text = Path(args.before).read_text(encoding="utf-8")
    after_text = Path(args.after).read_text(encoding="utf-8")
    result = verify(before_text, after_text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
#!/usr/bin/env python3
"""
Deterministic verification gate for the korean-yunmun skill.
Checks:
  - HB-1: Zero middle-dot (·) enumeration
  - HB-2: Zero "~가 아닌 ~" / "~가 아니라 ~" / "Not X, but Y" constructions
  - P0:   Character change rate (WARN > 30%, ABORT >= 50%)
  - S1:   High-confidence Korean & English AI-slop tells (em-dash, double passive, stock closers)
  - Mood: Basic preservation check for obligation/hedging markers
"""

import argparse
import difflib
import json
"""
Deterministic verification gate for the korean-yunmun skill.
Checks:
  - HB-1: Zero middle-dot (·) enumeration
  - HB-2: Zero "~가 아닌 ~" / "~가 아니라 ~" / "Not X, but Y" constructions
  - P0:   Character change rate (WARN > 30%, ABORT >= 50%)
  - S1:   High-confidence Korean & English AI-slop tells (em-dash, double passive, stock closers)
  - Mood: Basic preservation check for obligation/hedging markers
"""

import argparse
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

MIDDLE_DOT_ENUM_RE = re.compile(r"[가-힣A-Za-z0-9]\s*[·ㆍ•]\s*[가-힣A-Za-z0-9]")

NOT_X_BUT_Y_PATTERNS = [
    re.compile(r"(?:단순한|단순히)?\s*[^\n,.!?]{1,40}(?:이|가)\s*아닌\s+[^\n,.!?]{1,40}"),
    re.compile(r"(?:단순한|단순히)?\s*[^\n,.!?]{1,40}(?:이|가)\s*아니라\s+[^\n,.!?]{1,40}"),
    re.compile(r"[^\n,.!?]{1,30}라기보다(?:는)?\s+[^\n,.!?]{1,30}"),
    re.compile(r"것이\s*아니라"),
    re.compile(r"\b(?:it'?s\s+)?not\s+(?:just|only|merely)?\s*[^.!?\n]{1,60},?\s+(?:but|it'?s)\s+", re.IGNORECASE),
]

S1_TELL_PATTERNS = {
    "em_dash": re.compile(r"—| -- "),
    "double_passive": re.compile(r"되어지[고며는다졌]|지게\s*된다|보여진[다]"),
    "ko_in_terms_of": re.compile(r"에\s*있어서|에\s*있어\s"),
    "ko_stock_closer": re.compile(r"결론적으로|요약하자면|요약하면|시사하는\s*바가\s*크|라고\s*할\s*수\s*있"),
    "chatbot_residue": re.compile(r"도움이\s*되셨|I hope this helps|Let me know if you have|Great question!", re.IGNORECASE),
    "en_staged_opener": re.compile(r"\b(?:Let'?s dive in|Here'?s the thing|Read that again\.|Let that sink in\.)", re.IGNORECASE),
}

OBLIGATION_RE = re.compile(r"해야\s*한다|해야\s*합니다|할\s*필요가\s*있다")
HEDGING_RE = re.compile(r"일\s*수\s*있다|로\s*보인다|가능성이\s*있다|할\s*수도\s*있다")


def normalize(text: str) -> str:
    return unicodedata.normalize("NFC", text).strip()


def compute_change_rate(before: str, after: str) -> float:
    if not before:
        return 0.0
    ratio = difflib.SequenceMatcher(None, before, after).ratio()
    return round((1.0 - ratio) * 100.0, 2)


def find_matches(pattern: re.Pattern, text: str) -> list[str]:
    return [m.group(0).strip() for m in pattern.finditer(text)]


def verify(before: str, after: str) -> dict:
    before_n = normalize(before)
    after_n = normalize(after)

    change_rate = compute_change_rate(before_n, after_n)
    middle_dots = find_matches(MIDDLE_DOT_ENUM_RE, after_n)

    not_x_but_y = []
    for pat in NOT_X_BUT_Y_PATTERNS:
        not_x_but_y.extend(find_matches(pat, after_n))

    s1_hits = {}
    for name, pat in S1_TELL_PATTERNS.items():
        hits = find_matches(pat, after_n)
        if hits:
            s1_hits[name] = hits

    warnings = []
    failures = []

    if middle_dots:
        failures.append(f"HB-1 VIOLATION: middle-dot enumeration found ({len(middle_dots)} hits)")
    if not_x_but_y:
        failures.append(f"HB-2 VIOLATION: '~가 아닌/~가 아니라/Not X but Y' found ({len(not_x_but_y)} hits)")

    if change_rate >= 50.0:
        failures.append(f"P0 ABORT: change_rate {change_rate}% >= 50% (over-polishing)")
    elif change_rate > 30.0:
        warnings.append(f"P0 WARN: change_rate {change_rate}% > 30%")

    if s1_hits:
        warnings.append(f"S1 TELLS REMAINING: {', '.join(s1_hits.keys())}")

    before_ob = len(OBLIGATION_RE.findall(before_n))
    after_ob = len(OBLIGATION_RE.findall(after_n))
    if before_ob > 0 and after_ob == 0:
        warnings.append("MOOD WARN: obligation markers ('~해야 한다') disappeared completely")

    before_hd = len(HEDGING_RE.findall(before_n))
    after_hd = len(HEDGING_RE.findall(after_n))
    if before_hd > 0 and after_hd == 0:
        warnings.append("MOOD WARN: hedging markers ('~일 수 있다/~로 보인다') disappeared completely")

    if failures:
        status = "FAIL"
        exit_code = 2
    elif warnings:
        status = "WARN"
        exit_code = 1
    else:
        status = "PASS"
        exit_code = 0

    return {
        "status": status,
        "exit_code": exit_code,
        "change_rate_pct": change_rate,
        "hb1_middle_dot_hits": middle_dots,
        "hb2_not_x_but_y_hits": not_x_but_y,
        "s1_hits": s1_hits,
        "warnings": warnings,
        "failures": failures,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify korean-yunmun output against hard bans and gates.")
    parser.add_argument("--before", required=True, help="Path to original text file")
    parser.add_argument("--after", required=True, help="Path to edited text file")
    args = parser.parse_args()

    before_text = Path(args.before).read_text(encoding="utf-8")
    after_text = Path(args.after).read_text(encoding="utf-8")
    result = verify(before_text, after_text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
