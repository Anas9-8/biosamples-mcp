import pytest

from src.parser import parse_sample, parse_search
from src.record import describe


def values(sentence):
    return {field: d["value"] for field, d in parse_sample(sentence)["found"].items()}


def test_full_sentence_in_english_and_german():
    expected = {"organism": "Homo sapiens", "taxon_id": 9606, "material": "blood", "disease": "diabetes",
                "collection_date": "2023-06", "country": "Germany", "sex": "female", "age": "45"}
    assert values("Blood from a 45-year-old woman with diabetes, taken in Heidelberg in June 2023") == expected
    assert values("Blut von einer 45 Jahre alten Frau mit Diabetes, entnommen in Heidelberg im Juni 2023") == expected


def test_every_detail_says_where_it_came_from():
    found = parse_sample("Mouse liver from Berlin")["found"]
    assert found["country"] == {"value": "Germany", "from": "Berlin"}
    assert found["organism"] == {"value": "Mus musculus", "from": "Mouse"}


def test_nothing_is_invented():
    assert values("Human blood 2023") == {"organism": "Homo sapiens", "taxon_id": 9606, "material": "blood", "collection_date": "2023"}
    assert "disease" not in values("Human blood, no diabetes")
    assert "disease" not in values("Menschliches Blut ohne Diabetes")
    assert "material" not in values("Human with lung cancer")          # the tumour's place is not the sample's material
    assert "collection_date" not in values("Human blood 31.02.2023")


@pytest.mark.parametrize("said, stored", [("2023-06-15", "2023-06-15"), ("15.6.2023", "2023-06-15"), ("2023-06", "2023-06"), ("06.2023", "2023-06"),
                                          ("June 2023", "2023-06"), ("Juni 2023", "2023-06"), ("2023", "2023")])
def test_a_date_keeps_everything_that_was_said(said, stored):
    assert values(f"Human blood, {said}")["collection_date"] == stored
    assert describe("Human blood", {"collection_date": said})["details"]["collection_date"]["value"] == stored


@pytest.mark.parametrize("said", ["5/6/2023", "2023-13", "31.02.2023"])
def test_a_date_that_is_unclear_or_impossible_leads_to_a_question(said):
    assert "collection_date" not in values(f"Human blood, {said}")
    assert "collection_date" in [q["field"] for q in describe("Human blood from Berlin", {"collection_date": said})["questions"]]
    assert values("Letter that was delivered to us") == {}


def test_asks_for_place_and_time_and_then_builds_the_record():
    first = describe("Human blood sample")
    assert first["status"] == "question" and "record" not in first
    assert [q["field"] for q in first["questions"]] == ["collection_date", "country"]
    second = describe("Human blood sample", {"collection_date": "2023-06-15", "country": "Heidelberg"})
    assert second["status"] == "ready"
    assert second["details"]["country"] == {"value": "Germany", "from": "answer"}
    characteristics = second["record"]["characteristics"]
    assert characteristics["geographic location (country and/or sea)"] == [{"text": "Germany"}]
    assert characteristics["organism"][0]["ontologyTerms"] == ["http://purl.obolibrary.org/obo/NCBITaxon_9606"]
    assert "disease" not in characteristics


def test_two_possible_values_are_asked_not_chosen():
    result = describe("Human or mouse blood from Berlin 2023")
    assert [(q["field"], q["reason"]) for q in result["questions"]] == [("organism", "unclear")]
    solved = describe("Human or mouse blood from Berlin 2023", {"organism": "mouse"})
    assert solved["status"] == "ready" and solved["details"]["taxon_id"]["value"] == 10090


@pytest.mark.parametrize("field, value", [("collection_date", "2999"), ("collection_date", "2023-02-31"), ("collection_date", "yesterday"),
                                          ("age", "200"), ("sex", "x"), ("country", " "), ("organism", "unicorn")])
def test_wrong_answers_are_asked_again(field, value):
    questions = describe("Human blood from Berlin 2023", {field: value})["questions"]
    assert (field, "wrong") in [(q["field"], q["reason"]) for q in questions]


def test_really_unknown_is_allowed_with_the_official_words():
    assert describe("Human blood 2023", {"country": "not collected"})["status"] == "ready"


def test_human_checklist_asks_for_sex_and_age():
    assert [q["field"] for q in describe("Human blood from Berlin 2023", checklist="human")["questions"]] == ["sex", "age"]


def test_unknown_checklist_or_field_is_an_error():
    with pytest.raises(ValueError, match="Unknown checklist"):
        describe("Human blood", checklist="wrong")
    with pytest.raises(ValueError, match="Unknown field"):
        describe("Human blood", {"colour": "red"})


@pytest.mark.parametrize("question, years", [("after 2020", [2021, None]), ("since 2020", [2020, None]), ("before 2020", [None, 2019]),
                                             ("from 2020 to 2022", [2020, 2022]), ("in 2021", [2021, 2021]), ("nach 2020", [2021, None])])
def test_years_in_a_search(question, years):
    assert parse_search(f"human blood {question}")["years"] == years


def test_the_example_from_embl_ebi():
    filters = parse_search("Human blood samples collected in Europe after 2020 related to diabetes")
    assert (filters["organism"], filters["material"], filters["disease"], filters["years"]) == (["Homo sapiens"], ["blood"], ["diabetes"], [2021, None])
    assert "Germany" in filters["country"] and "USA" not in filters["country"]
