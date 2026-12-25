"""Finds sample details in an English or German sentence. Word lists and simple patterns, no AI model.

Every detail keeps the words it came from, so a person can check each decision.
If two values fit (human AND mouse), nothing is chosen: the person is asked.
"""
import json
import re
from datetime import date
from pathlib import Path

WORDS = json.loads((Path(__file__).parent / "words.json").read_text(encoding="utf-8"))
NEGATION = re.compile(r"\b(no|not|without|never|kein|keine|keinen|ohne|nicht)( (known|history of|signs of|bekannte|bekannten|any|have|has|had))? $")


def _entries():
    for field in ("organism", "material", "disease", "country"):
        for value, info in WORDS[field].items():
            for word in info["words"] if isinstance(info, dict) else info:
                yield word, field, value


# Long expressions first: "lung cancer" is a disease, so it must not also count as the material "lung".
ENTRIES = sorted(_entries(), key=lambda e: -len(e[0]))


def _find_words(text):
    """Returns {field: [(value, word), ...]} for every known expression."""
    lower, taken, found = text.lower(), set(), {}
    for word, field, value in ENTRIES:
        for match in re.finditer(rf"(?<!\w){re.escape(word)}(?!\w)", lower):
            spot = set(range(*match.span()))
            if spot & taken:
                continue
            taken |= spot
            if field == "disease" and NEGATION.search(lower[:match.start()]):
                continue
            if value not in [v for v, _ in found.get(field, [])]:
                found.setdefault(field, []).append((value, text[slice(*match.span())]))
    return found


def _find_date(text):
    """Returns (ISO date, words). Only what was said: "2023" stays "2023", no invented day or month.

    None if there is no date, if it does not exist (31.02.2023) or if it can be read in two ways (5/6/2023).
    """
    day = None
    if re.search(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", text):
        return None
    if m := re.search(r"\b((?:19|20)\d\d)-(\d\d)-(\d\d)\b", text):
        year, month, day = m.groups()
    elif m := re.search(r"\b(\d{1,2})\.(\d{1,2})\.((?:19|20)\d\d)\b", text):
        day, month, year = m.groups()
    elif m := re.search(rf"\b({'|'.join(WORDS['months'])}) ((?:19|20)\d\d)\b", text, re.IGNORECASE):
        month, year = WORDS["months"][m[1].lower()], m[2]
    elif m := re.search(r"\b((?:19|20)\d\d)-(\d\d)\b", text):
        year, month = m.groups()
    elif m := re.search(r"\b(\d{1,2})[./]((?:19|20)\d\d)\b", text):
        month, year = m.groups()
    elif m := re.search(r"\b((?:19|20)\d\d)\b", text):
        return m[1], m[1]
    else:
        return None
    try:
        found = date(int(year), int(month), int(day or 1)).isoformat()
    except ValueError:
        return None
    return found if day else found[:7], m[0]


def parse_sample(text):
    """Returns the details of ONE sample: {"found": {field: {"value", "from"}}, "unclear": {field: [values]}}."""
    found, unclear = {}, {}
    for field, hits in _find_words(text).items():
        if len(hits) == 1:
            found[field] = {"value": hits[0][0], "from": hits[0][1]}
        else:
            unclear[field] = [value for value, _ in hits]
    if "organism" in found:
        found["taxon_id"] = {"value": WORDS["organism"][found["organism"]["value"]]["taxon"], "from": found["organism"]["value"]}
    if hit := _find_date(text):
        found["collection_date"] = {"value": hit[0], "from": hit[1]}
    if m := re.search(r"\b(\d{1,3})[- ]?(?:years?|jahre|jährige[rn]?)\b", text, re.IGNORECASE):
        found["age"] = {"value": m[1], "from": m[0]}
    for sex, words in (("female", "female|woman|weiblich|weibliche|frau|patientin|spenderin"), ("male", "male|man|männlich|männliche|mann")):
        if m := re.search(rf"(?<!\w)(?:{words})(?!\w)", text, re.IGNORECASE):
            if "sex" in found:
                unclear["sex"] = ["female", "male"]
                del found["sex"]
            else:
                found["sex"] = {"value": sex, "from": m[0]}
    return {"found": found, "unclear": unclear}


def parse_search(text):
    """Returns the filters in a question such as "blood samples from Europe after 2020 with diabetes"."""
    hits, lower = _find_words(text), text.lower()
    filters = {field: [value for value, _ in values] for field, values in hits.items()}
    if re.search(r"\b(europe|european|europa|europäische)\b", lower):
        filters["country"] = [name for name, info in WORDS["country"].items() if info["europe"]]
    years = [int(y) for y in re.findall(r"\b((?:19|20)\d\d)\b", text)]
    if years:
        first, last = min(years), max(years)
        if re.search(rf"\b(after|nach) {first}\b", lower):
            first, last = first + 1, last if len(years) > 1 else None
        elif re.search(rf"\b(since|from|seit|ab) {first}\b", lower) and len(years) == 1:
            last = None
        elif re.search(rf"\b(before|vor) {first}\b", lower):
            first, last = None, first - 1
        filters["years"] = [first, last]
    return filters
