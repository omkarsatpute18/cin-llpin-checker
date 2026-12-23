"""Tests for batch processing, limits and input handling."""

import pytest

from core.constants import MAX_BATCH_SIZE, MAX_INPUT_LENGTH
from core.validator import validate_batch, validate_identifier


def test_mixed_batch():
    text = (
        "L17110MH1973PLC019786\n"
        "AAA-1234\n"
        "AAA1234\n"
        " aaa-1234 \n"
        "U12345XX2020ZZZ123456"
    )

    batch = validate_batch(text)

    assert batch.total_count == 5
    assert batch.valid_count == 3
    assert batch.invalid_count == 2
    assert batch.duplicate_count == 1
    assert batch.errors == []


@pytest.mark.parametrize("text", ["", "   ", "\n\n", "\t\n"])
def test_empty_batch(text):
    batch = validate_batch(text)

    assert batch.total_count == 0
    assert batch.errors


def test_empty_identifier():
    result = validate_identifier("  ")

    assert not result.valid
    assert result.errors


def test_ignore_empty_lines_and_preserve_line_numbers():
    batch = validate_batch("\nAAA-1234\n\nAAB-0101\n")

    assert batch.total_count == 2
    assert batch.results[0].line_number == 2
    assert batch.results[1].line_number == 4


def test_newline_formats():
    batch = validate_batch(
        "AAA-1234\r\nAAB-0101\nAAC-9147\rAAB-0202"
    )

    assert batch.total_count == 4
    assert batch.valid_count == 4


def test_duplicate_normalization():
    batch = validate_batch("AAA-1234\n\n aaa-1234 ")

    assert batch.total_count == 2
    assert batch.valid_count == 2
    assert batch.duplicate_count == 1

    assert not batch.results[0].is_duplicate
    assert batch.results[1].is_duplicate
    assert batch.results[1].duplicate_of == 1
    assert batch.results[1].line_number == 3


def test_duplicate_invalid_identifiers():
    batch = validate_batch("AAA1234\naaa1234")

    assert batch.total_count == 2
    assert batch.invalid_count == 2
    assert batch.duplicate_count == 1


def test_maximum_batch_size():
    text = "\n".join(
        f"AAA-{i:04d}"
        for i in range(1, MAX_BATCH_SIZE + 1)
    )

    batch = validate_batch(text)

    assert batch.total_count == MAX_BATCH_SIZE
    assert batch.valid_count == MAX_BATCH_SIZE
    assert batch.errors == []


def test_exceed_batch_size():
    text = "\n".join(
        f"AAA-{i:04d}"
        for i in range(1, MAX_BATCH_SIZE + 2)
    )

    batch = validate_batch(text)

    assert batch.total_count == 0
    assert any("Maximum" in error for error in batch.errors)


def test_input_length_limit():
    text = "A" * (MAX_INPUT_LENGTH + 1)

    batch = validate_batch(text)

    assert batch.total_count == 0
    assert any("Input cannot exceed" in e for e in batch.errors)


@pytest.mark.parametrize(
    "text",
    [
        "AAA-1234, AAB-0101",
        "AAA-1234;AAB-0101",
        "AAA-1234|AAB-0101",
        "AAA-1234 AAB-0101",
    ],
)
def test_multiple_identifiers_on_same_line(text):
    batch = validate_batch(text)

    assert batch.total_count == 1
    assert batch.invalid_count == 1
    assert batch.results[0].errors


@pytest.mark.parametrize(
    "identifier",
    [
        "12345678",
        "ABCDE1234F",
        "27ABCDE1234F1Z5",
    ],
)
def test_unsupported_identifiers(identifier):
    result = validate_identifier(identifier)

    assert not result.valid
    assert result.identifier_type == "Unknown"


def test_summary_consistency():
    batch = validate_batch("AAA-1234\nAAA1234\nAAA-1234")

    assert batch.total_count == (
        batch.valid_count + batch.invalid_count
    )