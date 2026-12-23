"""Tests for LLPIN validation and normalization."""

import pytest

from core.validator import validate_identifier


@pytest.mark.parametrize(
    "llpin",
    [
        "AAA-1234",
        "AAB-0101",
        "AAC-9147",
    ],
)
def test_valid_llpins(llpin):
    result = validate_identifier(llpin)

    assert result.valid
    assert result.identifier_type == "LLPIN"
    assert result.entity_type == "Limited Liability Partnership"
    assert result.llpin_prefix == llpin[:3]
    assert result.llpin_sequence == llpin[4:]
    assert result.errors == []


def test_llpin_unencoded_information():
    result = validate_identifier("AAA-1234")

    assert result.valid
    assert result.state is None
    assert result.incorporation_year is None
    assert result.listing_status is None
    assert result.industry_code is None
    assert result.company_type is None
    assert result.registration_number is None


@pytest.mark.parametrize(
    "llpin, expected_error",
    [
        ("AAA1234", "hyphen"),
        ("AA1-1234", "three English letters"),
        ("AAA-123", "four numeric digits"),
        ("AAA-12B4", "four numeric digits"),
        ("AAA-12345", "four numeric digits"),
        ("AAA_1234", "hyphen"),
        ("AAA--1234", "hyphen"),
        ("123-1234", "three English letters"),
    ],
)
def test_invalid_llpins(llpin, expected_error):
    result = validate_identifier(llpin)

    assert not result.valid
    assert any(expected_error in error for error in result.errors)


def test_lowercase_llpin_with_whitespace():
    result = validate_identifier("  aaa-1234  ")

    assert result.valid
    assert result.normalized == "AAA-1234"


def test_preserve_leading_zeros():
    result = validate_identifier("AAB-0101")

    assert result.valid
    assert result.llpin_sequence == "0101"


def test_reject_unicode_lookalike():
    # The middle character is Greek Alpha, not English A.
    result = validate_identifier("A\u0391A-1234")

    assert not result.valid
    assert any("non-ASCII" in error for error in result.errors)


def test_reject_unicode_case_expansion():
    result = validate_identifier("\u00dfAA-1234")

    assert not result.valid
    assert any("non-ASCII" in error for error in result.errors)