"""Tests for CIN validation and field extraction."""

import pytest

from core.validator import validate_identifier


def test_valid_cin():
    result = validate_identifier("L17110MH1973PLC019786")

    assert result.valid
    assert result.identifier_type == "CIN"
    assert result.entity_type == "Company"
    assert result.listing_status == "Listed"
    assert result.industry_code == "17110"
    assert result.state_code == "MH"
    assert result.state == "Maharashtra"
    assert result.incorporation_year == 1973
    assert result.company_type_code == "PLC"
    assert result.company_type == "Public Limited Company"
    assert result.registration_number == "019786"
    assert result.errors == []


@pytest.mark.parametrize(
    "code, expected_type",
    [
        ("PLC", "Public Limited Company"),
        ("PTC", "Private Limited Company"),
        ("OPC", "One Person Company"),
        ("NPL", "Not-for-Profit Licensed Company"),
        ("GOI", "Central Government Company"),
        ("SGC", "State Government Company"),
        ("FTC", "Private Limited Foreign Company Incorporated in India"),
        ("FLC", "Public Limited Foreign Company Incorporated in India"),
        ("ULL", "Public Unlimited Liability Company"),
        ("ULT", "Private Unlimited Liability Company"),
        ("GAP", "Public Guarantee and Association Company"),
        ("GAT", "Private Guarantee and Association Company"),
    ],
)
def test_company_classifications(code, expected_type):
    result = validate_identifier(f"U12345MH2020{code}123456")

    assert result.valid
    assert result.company_type == expected_type
    assert result.listing_status == "Unlisted"


@pytest.mark.parametrize(
    "code, expected_state, expected_roc",
    [
        ("CT", "Chhattisgarh", None),
        ("OR", "Odisha", None),
        ("TG", "Telangana", None),
        ("UR", "Uttarakhand", None),
        ("PN", "Maharashtra", "Pune"),
        ("TZ", "Tamil Nadu", "Coimbatore"),
        ("DN", "Dadra and Nagar Haveli", None),
        ("DD", "Daman and Diu", None),
    ],
)
def test_state_and_roc_codes(code, expected_state, expected_roc):
    result = validate_identifier(f"U12345{code}2020PTC123456")

    assert result.valid
    assert result.state == expected_state
    assert result.roc_jurisdiction == expected_roc


@pytest.mark.parametrize(
    "code, expected_state",
    [
        ("LH", "Ladakh"),
        ("MR", "Maharashtra"),
        ("ME", "Maharashtra"),
        ("DC", "Delhi"),
        ("WR", "West Bengal"),
        ("UW", "Uttar Pradesh"),
    ],
)
def test_provisional_state_codes(code, expected_state):
    result = validate_identifier(f"U12345{code}2020PTC123456")

    assert result.valid
    assert result.state == expected_state
    assert any("secondary evidence" in w for w in result.warnings)


@pytest.mark.parametrize(
    "cin, expected_year",
    [
        ("U74999RJ1857PLC000649", 1857),
        ("L99999MH1863PLC000002", 1863),
    ],
)
def test_historical_cins(cin, expected_year):
    result = validate_identifier(cin)

    assert result.valid
    assert result.incorporation_year == expected_year


def test_unusually_early_year():
    result = validate_identifier("U12345MH1800PTC123456")

    assert result.valid
    assert result.incorporation_year == 1800
    assert any("unusually early" in w for w in result.warnings)


@pytest.mark.parametrize(
    "cin, expected_error",
    [
        ("X17110MH1973PLC019786", "listing status"),
        ("L17A10MH1973PLC019786", "Industry code"),
        ("L171101H1973PLC019786", "two letters"),
        ("L17110XX1973PLC019786", "Unsupported state"),
        ("L17110MH19A3PLC019786", "four numeric digits"),
        ("L17110MH0000PLC019786", "cannot be 0000"),
        ("L17110MH2027PLC019786", "current year 2026"),
        ("L17110MH1973ZZZ019786", "Unsupported company"),
        ("L17110MH1973PL1019786", "three letters"),
        ("L17110MH1973PLC01978X", "six numeric digits"),
        ("L17110MH1973PLC01978", "exactly 21 characters"),
    ],
)
def test_invalid_cins(cin, expected_error):
    result = validate_identifier(cin, current_year=2026)

    assert not result.valid
    assert any(expected_error in error for error in result.errors)


def test_multiple_invalid_segments():
    result = validate_identifier("X12A45XX20A0ZZZ12B456")

    assert not result.valid
    assert len(result.errors) == 6


def test_lowercase_and_whitespace():
    result = validate_identifier("  l17110mh1973plc019786  ")

    assert result.valid
    assert result.normalized == "L17110MH1973PLC019786"


def test_missing_listing_character():
    """A CIN missing its initial listing code should report a length error."""

    result = validate_identifier("17110MH1973PLC019786")

    assert not result.valid
    assert result.identifier_type == "CIN"
    assert any("exactly 21 characters" in e for e in result.errors)