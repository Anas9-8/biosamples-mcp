"""The archive is replaced by recorded shapes here, so the tests need no internet."""
import httpx
import pytest

from src import archive
from src.mcp_server import fetch_biosample, search_biosamples


def sample(number, **details):
    return {"accession": f"SAMEA{number}", "name": "x", "characteristics": {k.replace("_", " "): [{"text": v}] for k, v in details.items()}}


@pytest.fixture
def web(monkeypatch):
    """Answers with the queued replies and counts the requests."""
    calls, replies = [], []

    def get(url, params, **_):
        calls.append((url, params))
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return httpx.Response(reply[0], json=reply[1])

    monkeypatch.setattr(archive.httpx, "get", get)
    monkeypatch.setattr(archive.time, "sleep", lambda seconds: None)
    archive._memory.clear()
    return calls, replies


def test_records_without_place_or_time_are_shown_separately(web):
    calls, replies = web
    place = "geographic location (country and/or sea)"
    replies.append((200, {"_embedded": {"samples": [
        sample(1, **{place: "Germany: Heidelberg", "collection date": "2021-05-01"}),
        sample(2, **{place: "Germany", "collection date": "2019"}),
        sample(3, **{place: "not provided", "collection date": "2022"}),
        sample(4, **{place: "USA"}),
    ]}}))
    result = search_biosamples("Human blood in Europe after 2020 with diabetes")
    assert [s["accession"] for s in result["fits"]] == ["SAMEA1"]
    assert [s["accession"] for s in result["place_or_time_not_stated"]] == ["SAMEA3"]
    assert result["counts"] == {"fits": 1, "not stated": 1, "does not fit": 2}
    assert ("text", "diabetes") in calls[0][1] and ("filter", "attr:tissue:blood") in calls[0][1]


def test_the_same_question_is_asked_only_once(web):
    calls, replies = web
    replies.append((200, {}))
    assert search_biosamples("mouse liver")["looked_at"] == 0
    search_biosamples("mouse liver")
    assert len(calls) == 1


def test_a_busy_archive_gets_a_second_chance(web):
    calls, replies = web
    replies += [(503, {}), (200, {})]
    assert "fits" in search_biosamples("mouse liver") and len(calls) == 2


@pytest.mark.parametrize("replies_, kind", [([(503, {}), (503, {})], "archive"), ([httpx.ConnectError("x")], "archive"), ([(404, {})], "input")])
def test_errors_say_who_has_to_act(web, replies_, kind):
    web[1].extend(replies_)
    assert fetch_biosample("SAMEA1")["type"] == kind


def test_wrong_input_never_reaches_the_archive(web):
    assert fetch_biosample("../secret")["type"] == "input"
    assert search_biosamples("hello")["type"] == "input"
    assert web[0] == []


def test_fetch_says_what_a_record_lacks(web):
    web[1].append((200, sample(1, organism="Homo sapiens", tissue="blood", **{"collection date": "missing"})))
    assert fetch_biosample("SAMEA1")["missing"] == ["collection_date", "country"]


def test_there_is_no_way_to_send():
    from pathlib import Path
    code = "".join(p.read_text(encoding="utf-8") for p in Path(archive.__file__).parent.glob("*.py"))
    assert ".post(" not in code and ".put(" not in code
