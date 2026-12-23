"""Integration tests for the Flask CIN and LLPIN checker."""

import pytest

from html import escape

from app import app
from core.constants import MAX_BATCH_SIZE, MAX_INPUT_LENGTH


@pytest.fixture
def client():
    """Create an isolated Flask test client."""

    with app.test_client() as test_client:
        yield test_client


def test_home_page(client):
    response = client.get("/")
    content = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Check CINs" in content
    assert 'name="identifiers"' in content
    assert "Results will appear here" in content


def test_valid_cin_submission(client):
    response = client.post(
        "/",
        data={"identifiers": "L17110MH1973PLC019786"},
    )

    content = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Valid format" in content
    assert "Maharashtra" in content
    assert "1973" in content
    assert "Listed" in content
    assert "Public Limited Company" in content
    assert "019786" in content


def test_valid_llpin_submission(client):
    response = client.post(
        "/",
        data={"identifiers": "AAA-1234"},
    )

    content = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Valid format" in content
    assert "Limited Liability Partnership" in content
    assert "Not encoded" in content
    assert "Not applicable" in content


def test_mixed_batch_submission(client):
    text = (
        "L17110MH1973PLC019786\n"
        "AAA-1234\n"
        "AAA1234\n"
        "U12345XX2020ZZZ123456\n"
        "aaa-1234"
    )

    response = client.post(
        "/",
        data={"identifiers": text},
    )

    content = response.get_data(as_text=True)

    assert response.status_code == 200
    assert content.count("Valid format") == 3
    assert content.count("Invalid or unsupported") == 2
    assert "Duplicate identifier" in content
    assert "Unsupported state or ROC code" in content
    assert "Unsupported company classification" in content


def test_empty_submission(client):
    response = client.post(
        "/",
        data={"identifiers": ""},
    )

    assert response.status_code == 200
    assert (
        "Please enter at least one CIN or LLPIN"
        in response.get_data(as_text=True)
    )


def test_batch_limit(client):
    text = "\n".join(
        "AAA-1234"
        for _ in range(MAX_BATCH_SIZE + 1)
    )

    response = client.post(
        "/",
        data={"identifiers": text},
    )

    assert response.status_code == 200
    assert (
        f"Maximum {MAX_BATCH_SIZE} identifiers"
        in response.get_data(as_text=True)
    )


def test_input_character_limit(client):
    text = "A" * (MAX_INPUT_LENGTH + 1)

    response = client.post(
        "/",
        data={"identifiers": text},
    )

    content = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Input cannot exceed" in content

    # Oversized input should not be returned to the browser.
    assert text[:120] not in content


def test_http_request_limit(client):
    oversized_input = "A" * (
        app.config["MAX_CONTENT_LENGTH"] + 1
    )

    response = client.post(
        "/",
        data={"identifiers": oversized_input},
    )

    assert response.status_code == 413
    assert (
        "The submitted request is too large"
        in response.get_data(as_text=True)
    )


def test_html_input_is_escaped(client):
    payload = "</textarea><script>alert(1)</script>"

    response = client.post(
        "/",
        data={"identifiers": payload},
    )

    content = response.get_data(as_text=True)

    assert response.status_code == 200

    # User-supplied HTML must never be rendered as executable markup.
    assert payload not in content
    assert escape(payload) in content


def test_post_response_is_not_cached(client):
    response = client.post(
        "/",
        data={"identifiers": "AAA-1234"},
    )

    assert response.headers.get("Cache-Control") == "no-store"


def test_security_headers(client):
    response = client.get("/")

    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "DENY"
    assert response.headers.get("Referrer-Policy") == "no-referrer"


@pytest.mark.parametrize(
    "path, expected_content",
    [
        ("/static/css/style.css", "--paper"),
        ("/static/js/main.js", "updateInputState"),
    ],
)
def test_static_assets(client, path, expected_content):
    response = client.get(path)

    assert response.status_code == 200
    assert expected_content in response.get_data(as_text=True)


def test_missing_listing_character_regression(client):
    response = client.post(
        "/",
        data={"identifiers": "17110MH1973PLC019786"},
    )

    content = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Invalid or unsupported" in content
    assert (
        "CIN must contain exactly 21 characters. Received 20."
        in content
    )


def test_provisional_region_warning(client):
    response = client.post(
        "/",
        data={"identifiers": "U12345MR2020PTC123456"},
    )

    content = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Valid format" in content
    assert "secondary evidence" in content