"""Reads from the public BioSamples archive of EMBL-EBI. Read only: there is no function that sends a record."""
import re
import time

import httpx

from src.parser import WORDS, parse_search
from src.record import CHECKLISTS, MISSING_VALUES, check_value

URL = "https://www.ebi.ac.uk/biosamples/samples"
KEEP_SECONDS = 600              # the same question within ten minutes is answered from memory
PAUSE_SECONDS = 0.3            # at most about three requests per second
LOOK_AT = 60                    # larger answers take the archive half a minute
_memory, _last = {}, [0.0]
# Laboratories use different names for the same detail
NAMES = {
    "organism": ["organism"], "material": ["tissue", "organism part", "tissue_type", "source_name"],
    "disease": ["disease", "disease state", "disease_state", "health_state", "disease or disorder", "health state"], "sex": ["sex", "gender"], "age": ["age"],
    "collection_date": ["collection date", "collection_date"],
    "country": ["geographic location (country and/or sea)", "geo loc name", "geographic location", "geo_loc_name", "country"],
}


class ArchiveError(Exception):
    """The archive did not answer or refused. The input was fine."""


def _get(url, params=()):
    key = (url, tuple(params))
    if key in _memory and time.monotonic() - _memory[key][0] < KEEP_SECONDS:
        return _memory[key][1]
    for attempt in (1, 2):
        time.sleep(max(0.0, _last[0] + PAUSE_SECONDS - time.monotonic()))
        _last[0] = time.monotonic()
        try:
            answer = httpx.get(url, params=list(params), timeout=30, headers={"Accept": "application/json"})
        except httpx.HTTPError as problem:
            raise ArchiveError("The archive cannot be reached. Check the internet connection and try again.") from problem
        if answer.status_code == 429 or answer.status_code >= 500:
            if attempt == 1:
                time.sleep(2)
                continue
            raise ArchiveError(f"The archive is busy or has a fault (code {answer.status_code}). Try again later.")
        break
    if answer.status_code in (403, 404):
        raise ValueError("There is no public sample with this number.")
    if answer.status_code >= 400:
        raise ArchiveError(f"The archive refused the request (code {answer.status_code}).")
    _memory[key] = (time.monotonic(), answer.json())
    return _memory[key][1]


def read(sample):
    """Reduces a long archive record to the seven details, whatever the laboratory called them."""
    characteristics = sample.get("characteristics", {})
    details = {}
    for field, names in NAMES.items():
        values = [entry.get("text", "") for name in names for entry in characteristics.get(name, [])]
        details[field] = next((v for v in values if v and v.lower() not in MISSING_VALUES + ("missing", "unknown", "n/a", "na")), None)
    return {"accession": sample.get("accession"), "name": sample.get("name"), **details}


def _compare(sample, filters):
    """Returns "fits", "does not fit" or "not stated" for place and time."""
    answers = []
    if "country" in filters:
        place = (sample["country"] or "").split(":")[0].strip().lower()
        names = {w for c in filters["country"] for w in [c.lower(), *WORDS["country"][c]["words"]]}
        answers.append("not stated" if not place else "fits" if place in names else "does not fit")
    if "years" in filters:
        year = re.search(r"\b(?:19|20)\d\d\b", sample["collection_date"] or "")
        first, last = filters["years"]
        answers.append("not stated" if not year else "fits" if (first or 0) <= int(year[0]) <= (last or 9999) else "does not fit")
    return next((a for a in ("does not fit", "not stated") if a in answers), "fits")


def search(question, limit=10):
    """Searches with a sentence. Place and time are compared here, because many records do not state them."""
    filters = parse_search(question)
    if not filters:
        raise ValueError("No organism, material, disease, place or year was recognised in the question.")
    params = [("size", str(LOOK_AT))]
    if "disease" in filters:
        params.append(("text", " ".join(filters["disease"])))
    for field, name in (("organism", "organism"), ("material", "tissue")):
        params += [("filter", f"attr:{name}:{value}") for value in filters.get(field, [])]
    samples = [read(s) for s in _get(URL, params).get("_embedded", {}).get("samples", [])]
    groups = {"fits": [], "not stated": [], "does not fit": []}
    for sample in samples:
        groups[_compare(sample, filters)].append(sample)
    return {
        "understood": filters,
        "looked_at": len(samples),
        "counts": {name: len(group) for name, group in groups.items()},
        "fits": groups["fits"][:limit],
        "place_or_time_not_stated": groups["not stated"][:limit],
        "note": f"Only the first {LOOK_AT} records of the archive's answer are compared.",
    }


def fetch(accession, checklist="basic"):
    """Reads one public record and says what the checklist misses in it."""
    if not re.fullmatch(r"SAM(EA|N|D|EG)\d+", accession.strip()):
        raise ValueError("A sample number looks like SAMEA112654119 or SAMN39198001.")
    if checklist not in CHECKLISTS:
        raise ValueError(f"Unknown checklist '{checklist}'. Choose one of: {', '.join(CHECKLISTS)}")
    sample = read(_get(f"{URL}/{accession.strip()}"))
    missing = [f for f in CHECKLISTS[checklist]["required"] if not sample[f]]
    date_problem = sample["collection_date"] and check_value("collection_date", sample["collection_date"][:10])
    return {**sample, "checklist": checklist, "missing": missing, "problems": [date_problem] if date_problem else []}
