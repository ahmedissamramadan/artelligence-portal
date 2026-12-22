#!/usr/bin/env python3
"""Builds state/state.json, the one file the Android app's home screen reads.

That file is public, so this script is the guard and not the author's care: every
line is checked against the blocked terms and patterns below, and the build refuses
to write anything that matches. The JSON is generated, never hand-edited.

    python3 state/build_state.py           # write state/state.json
    python3 state/build_state.py --check   # fail if the committed file is stale or unsafe
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "state_source.json"
OUTPUT = ROOT / "state.json"

# Cairo is UTC+2 all year: Egypt reinstated DST in 2023, but the state line only needs
# the hour he reads, so the offset is fixed here and the app shows the file's own label.
CAIRO = timezone(timedelta(hours=2))

# Never publishable, in either language, in any field.
BLOCKED_TERMS = [
    # People and counterparties, in either language.
    "tohamy", "tahami", "توهامي", "طحامي",
    "sindian", "سنديان",
    "ashraf", "أشرف",
    "hesham", "هشام",
    "partner", "شريك", "ownership", "ملكية", "investor", "مستثمر", "استثمار",
    "client", "عميل", "counterparty", "طرف",
    # Account, access and setup: never in a public file, however it is phrased.
    "token", "توكن", "key", "مفتاح", "account", "حساب", "login", "دخول",
    "password", "باسورد", "supabase", "سوبابيز", "billing", "فاتورة",
    # Decisions, terms and money.
    "decision", "قرار", "domain", "دومين", "contract", "عقد", "equity", "أسهم",
    "khem",
    # The exact decisions that were leaking, kept as phrases so they cannot slip back in.
    "نسيب الاثنين", "نوقف واحد", "الدومين ينقل", "مالك ولا شريك", "قايمة المستثمرين",
    # Health and personal life.
    "health", "hospital", "diagnosis", "صحة", "مرض", "مستشفى", "علاج",
    "salary", "راتب", "معاش",
]

# Never publishable as a shape, whatever the surrounding words say.
BLOCKED_PATTERNS = [
    (r"\d[\d,\.]*\s*(egp|جنيه|ج\.م|usd|دولار|ريال|aed|sar|eur|يورو)\b", "money figure"),
    (r"[$€£]\s*\d", "money figure"),
    (r"\b\d{4,}\b", "long number"),
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", "email address"),
    (r"\+?\d[\d\s\-]{7,}\d", "phone number"),
    (r"\bhttps?://", "link"),
]

GROUPS = ["running", "waiting", "done_today"]
MAX_LINES = 6
MAX_CHARS = 90


class Blocked(Exception):
    pass


def check_line(where, text):
    if not isinstance(text, str):
        raise Blocked("%s is not text" % where)
    value = text.strip()
    if not value:
        return ""
    if len(value) > MAX_CHARS:
        raise Blocked("%s is %d characters, the limit is %d" % (where, len(value), MAX_CHARS))
    lowered = value.lower()
    for term in BLOCKED_TERMS:
        if term in lowered:
            raise Blocked("%s contains a blocked term (%s)" % (where, term))
    for pattern, label in BLOCKED_PATTERNS:
        if re.search(pattern, value, re.IGNORECASE):
            raise Blocked("%s contains a %s" % (where, label))
    return value


def build():
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    date = str(source.get("date", "")).strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise Blocked("date must be yyyy-mm-dd")

    out = {
        "date": date,
        "updated_label_ar": check_line("updated_label_ar", source.get("updated_label_ar", "")),
        "updated_label_en": check_line("updated_label_en", source.get("updated_label_en", "")),
    }

    for group in GROUPS:
        rows = source.get(group, [])
        if not isinstance(rows, list):
            raise Blocked("%s must be a list" % group)
        if len(rows) > MAX_LINES:
            raise Blocked("%s has %d lines, the limit is %d" % (group, len(rows), MAX_LINES))
        clean = []
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                raise Blocked("%s[%d] must be an object" % (group, index))
            where = "%s[%d]" % (group, index)
            title_ar = check_line(where + ".title_ar", row.get("title_ar", ""))
            title_en = check_line(where + ".title_en", row.get("title_en", ""))
            detail_ar = check_line(where + ".detail_ar", row.get("detail_ar", ""))
            detail_en = check_line(where + ".detail_en", row.get("detail_en", ""))
            if not title_ar or not title_en:
                raise Blocked("%s needs a title in both languages" % where)
            clean.append({
                "title_ar": title_ar,
                "title_en": title_en,
                "detail_ar": detail_ar,
                "detail_en": detail_en,
            })
        out[group] = clean

    out["generated_at"] = datetime.now(CAIRO).strftime("%Y-%m-%dT%H:%M:%S%z")
    return out


def main():
    check_only = "--check" in sys.argv
    try:
        data = build()
    except Blocked as error:
        print("refused: %s" % error, file=sys.stderr)
        return 1
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if check_only:
        current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
        # generated_at moves on every run, so compare the parsed content without it.
        def without_stamp(blob):
            try:
                parsed = json.loads(blob)
            except Exception:
                return None
            parsed.pop("generated_at", None)
            return parsed
        if without_stamp(current) != without_stamp(text):
            print("state.json is out of date with state_source.json; run the build", file=sys.stderr)
            return 1
        print("state.json is current and clean")
        return 0
    OUTPUT.write_text(text, encoding="utf-8")
    print("wrote %s" % OUTPUT.relative_to(ROOT.parent))
    return 0


if __name__ == "__main__":
    sys.exit(main())
