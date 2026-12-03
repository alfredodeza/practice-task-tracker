"""What someone types into the search is only ever text to look for."""
from app import app

client = app.test_client()


def test_search_treats_input_as_text():
    # A quote that would end the text and add a condition that is always true.
    tasks = client.get("/search", query_string={"q": "' OR '1'='1' --"}).get_json()
    assert tasks == []
