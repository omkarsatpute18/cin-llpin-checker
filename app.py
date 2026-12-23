"""Flask application for the CIN and LLPIN checker."""

from flask import Flask, render_template, request

from core.constants import (
    MAX_BATCH_SIZE,
    MAX_INPUT_LENGTH,
)
from core.schemas import BatchResult
from core.validator import validate_batch


app = Flask(
    __name__,
    static_folder="public/static",
    static_url_path="/static",
)

# HTTP request limits provide additional protection beyond
# the character and batch limits enforced by the validator.
app.config.update(
    MAX_CONTENT_LENGTH=1024 * 1024,
    MAX_FORM_MEMORY_SIZE=1024 * 1024,
)


@app.route("/", methods=["GET", "POST"])
def index():
    """Display the checker and process submitted identifiers."""

    input_text = ""
    batch = None

    if request.method == "POST":
        submitted_text = request.form.get("identifiers", "")

        batch = validate_batch(submitted_text)

        # Avoid unnecessarily returning oversized input to the browser.
        if len(submitted_text) <= MAX_INPUT_LENGTH:
            input_text = submitted_text

    return render_template(
        "index.html",
        input_text=input_text,
        batch=batch,
        max_batch_size=MAX_BATCH_SIZE,
        max_input_length=MAX_INPUT_LENGTH,
    )


@app.errorhandler(413)
def request_too_large(error):
    """Return a clear error when an HTTP request exceeds its limit."""

    batch = BatchResult(
        errors=[
            "The submitted request is too large. "
            "Please reduce the input size and try again."
        ]
    )

    return render_template(
        "index.html",
        input_text="",
        batch=batch,
        max_batch_size=MAX_BATCH_SIZE,
        max_input_length=MAX_INPUT_LENGTH,
    ), 413


@app.after_request
def set_response_headers(response):
    """Set basic security and privacy-related response headers."""

    if request.method == "POST":
        response.headers["Cache-Control"] = "no-store"

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"

    return response


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
    )