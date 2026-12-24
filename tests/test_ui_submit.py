"""The page must show a preview and may only send after a click. Runs when Streamlit is installed."""
from pathlib import Path
from unittest.mock import patch

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

PAGE = str(Path(__file__).parents[1] / "ui" / "pages" / "03_ai_submit.py")
PREVIEW = {"result": {"status": "needs_confirmation", "preview": {"organism": "Homo sapiens", "tissue": "liver"}}}
SENT = {"result": {"status": "submitted", "accession": "SAMEA000", "submitted_metadata": {}}}


def button(app, label):
    return next(b for b in app.button if b.label == label)


def test_nothing_is_sent_without_the_second_click():
    with patch("ui.utils.api_client.smart_submit", side_effect=[PREVIEW, SENT]) as call:
        app = AppTest.from_file(PAGE, default_timeout=20).run()
        app.text_area[0].set_value("Human liver biopsy from 2023").run()
        button(app, "Analyze Description").click().run()
        assert not app.exception
        assert "confirm" not in call.call_args.kwargs
        assert any("Nothing has been sent" in w.value for w in app.warning)
        button(app, "Send to the public archive").click().run()
        assert not app.exception
        assert call.call_args.kwargs["confirm"] is True
        assert any("SAMEA000" in m.value for m in app.markdown)
