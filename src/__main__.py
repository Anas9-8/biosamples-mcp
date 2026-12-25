"""The same tool without AI, in the terminal: python -m src "Human blood sample from Heidelberg"."""
import json
import sys

from src.record import describe

if len(sys.argv) < 2:
    sys.exit('Usage: python -m src "Human blood sample from Heidelberg"')
sentence, answers = " ".join(sys.argv[1:]), {}
while (result := describe(sentence, answers))["status"] == "question":
    first = result["questions"][0]
    answers[first["field"]] = input(first["question"] + "\n> ")
print(json.dumps(result["record"], indent=2, ensure_ascii=False))
