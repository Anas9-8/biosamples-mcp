"""Checks sample details against a checklist, asks for what is missing and builds the finished record."""
import json
import re
from datetime import date
from pathlib import Path

from src.parser import WORDS, parse_sample

CHECKLISTS = json.loads((Path(__file__).parent / "checklists.json").read_text(encoding="utf-8"))
# The archives accept these words when a value is really unknown. Better than an invented value.
MISSING_VALUES = ("not collected", "not provided", "not applicable", "restricted access")
QUESTIONS = {
    "organism": "Which organism is the sample from? For example: human, mouse",
    "material": "What was taken? For example: blood, liver, urine",
    "collection_date": "When was the sample taken? For example: 2023-06-15, 2023-06 or 2023",
    "country": "In which country was the sample taken?",
    "disease": "Is there a disease? Write 'healthy' if not",
    "sex": "Is the donor female or male?",
    "age": "How old is the donor in years?",
}
# The names the archive uses for the same details
ARCHIVE_NAMES = {
    "organism": "organism", "material": "tissue", "disease": "disease", "sex": "sex", "age": "age",
    "collection_date": "collection date", "country": "geographic location (country and/or sea)",
}


def check_value(field, value):
    """Returns None if the value is fine, otherwise one sentence that says what is wrong."""
    value = str(value).strip()
    if value in MISSING_VALUES:
        return None
    if field == "collection_date":
        if not re.fullmatch(r"\d{4}(-\d\d(-\d\d)?)?", value):
            return "The date must look like 2023-06-15, 2023-06 or 2023"
        try:
            date.fromisoformat((value + "-01-01")[:10])
        except ValueError:
            return f"The date {value} does not exist"
        if value > date.today().isoformat():
            return f"The date {value} is in the future"
    if field == "age" and not (value.isdigit() and int(value) <= 120):
        return "The age must be a whole number from 0 to 120"
    if field == "sex" and value not in ("female", "male"):
        return "The sex must be female, male or one of: " + ", ".join(MISSING_VALUES)
    if field == "organism" and value not in WORDS["organism"]:
        return "This tool only knows: " + ", ".join(WORDS["organism"])
    return None if value else "The answer is empty"


def describe(sentence, answers=None, checklist="basic"):
    """One step of the conversation: sentence plus answers so far in, questions or the finished record out."""
    if checklist not in CHECKLISTS:
        raise ValueError(f"Unknown checklist '{checklist}'. Choose one of: {', '.join(CHECKLISTS)}")
    unknown = [name for name in answers or {} if name not in QUESTIONS]
    if unknown:
        raise ValueError(f"Unknown field '{unknown[0]}'. Choose one of: {', '.join(QUESTIONS)}")
    parsed = parse_sample(sentence)
    details = {field: dict(d) for field, d in parsed["found"].items()}
    for field, answer in (answers or {}).items():
        read = parse_sample(str(answer))["found"].get(field)       # "Maus" becomes "Mus musculus"
        details[field] = {"value": read["value"] if read else str(answer).strip(), "from": "answer"}
    organism = details.get("organism", {}).get("value")
    if organism in WORDS["organism"]:
        details["taxon_id"] = {"value": WORDS["organism"][organism]["taxon"], "from": organism}

    rules, questions = CHECKLISTS[checklist], []
    for field, question in QUESTIONS.items():
        if field in details:
            if problem := check_value(field, details[field]["value"]):
                questions.append({"field": field, "reason": "wrong", "question": f"{problem}. {question}"})
        elif field in parsed["unclear"]:
            choice = " or ".join(parsed["unclear"][field])
            questions.append({"field": field, "reason": "unclear", "question": f"More than one fits: {choice}. {question}"})
        elif field in rules["required"]:
            questions.append({"field": field, "reason": "missing", "question": question})
    result = {
        "status": "question" if questions else "ready",
        "checklist": checklist,
        "details": details,
        "questions": questions,
        "recommended": [f for f in rules["recommended"] if f not in details and f not in parsed["unclear"]],
    }
    if not questions:
        result["record"] = build(details)
    return result


def build(details):
    """The record in the format of the archive. This tool never sends it: a person does that, with their own account."""
    value = {field: str(d["value"]) for field, d in details.items()}
    characteristics = {ARCHIVE_NAMES[f]: [{"text": value[f]}] for f in ARCHIVE_NAMES if f in value}
    if "taxon_id" in value:
        characteristics["organism"][0]["ontologyTerms"] = [f"http://purl.obolibrary.org/obo/NCBITaxon_{value['taxon_id']}"]
    return {"name": f"{value['organism']}, {value['material']}, {value['collection_date']}", "characteristics": characteristics}
