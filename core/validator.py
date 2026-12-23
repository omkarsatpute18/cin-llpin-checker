"""Deterministic CIN and LLPIN validation engine."""

import re
from datetime import date

from core.constants import (
    CIN_LENGTH,
    LLPIN_LENGTH,
    MAX_BATCH_SIZE,
    MAX_INPUT_LENGTH,
    EARLY_YEAR_WARNING_BEFORE,
    LISTING_STATUS_CODES,
    STATE_CODES,
    ROC_JURISDICTIONS,
    PROVISIONAL_STATE_CODES,
    COMPANY_TYPE_CODES,
)

from core.schemas import (
    IdentifierType,
    ValidationResult,
    BatchResult,
)


def _detect_identifier_type(value: str) -> IdentifierType:
    """Infer the likely identifier type, including malformed inputs."""

    if len(value) == CIN_LENGTH:
        return "CIN"

    # Detect a CIN with a missing initial listing character.
    if re.fullmatch(
        r"[0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}",
        value,
    ):
        return "CIN"

    if "-" in value and len(value) <= 12:
        return "LLPIN"

    if re.match(r"^[A-Z][0-9]{2}", value):
        return "CIN"

    if re.match(r"^[A-Z]{3}[0-9]", value):
        return "LLPIN"

    if len(value) in (7, 8, 9) and value[:3].isalpha():
        return "LLPIN"

    if len(value) in (19, 20, 22, 23) and value[0].isalpha():
        return "CIN"

    return "Unknown"

def _validate_cin(
    result: ValidationResult,
    current_year: int,
) -> None:
    """Validate and decode each of the six CIN segments."""

    value = result.normalized

    if len(value) != CIN_LENGTH:
        result.errors.append(
            f"CIN must contain exactly {CIN_LENGTH} characters. "
            f"Received {len(value)}."
        )
        return

    # Extract the six CIN segments.
    listing = value[0]
    industry = value[1:6]
    state = value[6:8]
    year = value[8:12]
    company_type = value[12:15]
    registration = value[15:21]

    # Segment 1: Listing status
    if listing not in LISTING_STATUS_CODES:
        result.errors.append(
            f"Invalid listing status '{listing}'. Expected L or U."
        )
    else:
        result.listing_status = LISTING_STATUS_CODES[listing]

    # Segment 2: Industry code
    if not re.fullmatch(r"[0-9]{5}", industry):
        result.errors.append(
            "Industry code must contain exactly five numeric digits."
        )
    else:
        result.industry_code = industry

    # Segment 3: State or registration jurisdiction
    if not re.fullmatch(r"[A-Z]{2}", state):
        result.errors.append(
            "State or ROC code must contain exactly two letters."
        )
    else:
        result.state_code = state

        if state not in STATE_CODES:
            result.errors.append(
                f"Unsupported state or ROC code '{state}'. "
                "Verify the identifier with official MCA records."
            )
        else:
            result.state = STATE_CODES[state]
            result.roc_jurisdiction = ROC_JURISDICTIONS.get(state)

            if state in PROVISIONAL_STATE_CODES:
                result.warnings.append(
                    f"Region code '{state}' is supported by "
                    "secondary evidence. Official verification "
                    "is recommended."
                )

    # Segment 4: Incorporation year
    if not re.fullmatch(r"[0-9]{4}", year):
        result.errors.append(
            "Incorporation year must contain exactly four numeric digits."
        )
    else:
        year_number = int(year)

        if year_number == 0:
            result.errors.append(
                "Incorporation year cannot be 0000."
            )

        elif year_number > current_year:
            result.errors.append(
                f"Incorporation year {year_number} cannot be "
                f"greater than the current year {current_year}."
            )

        else:
            result.incorporation_year = year_number

            if year_number < EARLY_YEAR_WARNING_BEFORE:
                result.warnings.append(
                    f"Incorporation year {year_number} is unusually early. "
                    "Verify against official historical records."
                )

    # Segment 5: Company classification
    if not re.fullmatch(r"[A-Z]{3}", company_type):
        result.errors.append(
            "Company classification must contain exactly three letters."
        )
    else:
        result.company_type_code = company_type

        if company_type not in COMPANY_TYPE_CODES:
            result.errors.append(
                f"Unsupported company classification '{company_type}'. "
                "Verify the identifier with official MCA records."
            )
        else:
            result.company_type = COMPANY_TYPE_CODES[company_type]

    # Segment 6: Registration number
    if not re.fullmatch(r"[0-9]{6}", registration):
        result.errors.append(
            "Registration number must contain exactly six numeric digits."
        )
    else:
        result.registration_number = registration


def _validate_llpin(result: ValidationResult) -> None:
    """Validate the LLPIN prefix, separator and numeric sequence."""

    value = result.normalized

    # Check overall length.
    if len(value) != LLPIN_LENGTH:
        result.errors.append(
            f"LLPIN must contain exactly {LLPIN_LENGTH} characters. "
            f"Received {len(value)}."
        )

    # Check alphabetic prefix.
    prefix = value[:3]

    if not re.fullmatch(r"[A-Z]{3}", prefix):
        result.errors.append(
            "LLPIN must begin with exactly three English letters."
        )
    else:
        result.llpin_prefix = prefix

    # Check hyphen position and uniqueness.
    if value[3:4] != "-" or value.count("-") != 1:
        result.errors.append(
            "LLPIN must contain exactly one hyphen at position four. "
            "Expected format: AAA-1234."
        )
        return

    # Check numeric sequence.
    sequence = value[4:]

    if not re.fullmatch(r"[0-9]{4}", sequence):
        result.errors.append(
            "LLPIN must end with exactly four numeric digits."
        )
    else:
        result.llpin_sequence = sequence


def validate_identifier(
    value: str,
    line_number: int = 1,
    *,
    current_year: int | None = None,
) -> ValidationResult:
    """Normalize and validate a single identifier."""

    trimmed = value.strip()

    # Avoid converting non-ASCII characters into valid-looking identifiers.
    normalized = trimmed.upper() if trimmed.isascii() else trimmed

    result = ValidationResult(
        original=value,
        normalized=normalized,
        line_number=line_number,
    )

    if not normalized:
        result.errors.append("Identifier cannot be empty.")
        return result

    if not trimmed.isascii():
        result.errors.append(
            "Identifier contains unsupported non-ASCII characters."
        )
        return result

    if any(character.isspace() for character in normalized):
        result.errors.append(
            "Internal whitespace is not allowed. "
            "Enter one complete identifier per line."
        )
        return result

    if any(separator in normalized for separator in (",", ";", "|")):
        result.errors.append(
            "Enter one identifier per line, without comma, "
            "semicolon or pipe separators."
        )
        return result

    result.identifier_type = _detect_identifier_type(normalized)

    if result.identifier_type == "CIN":
        year_limit = (
            current_year if current_year is not None
            else date.today().year
        )
        _validate_cin(result, year_limit)

    elif result.identifier_type == "LLPIN":
        _validate_llpin(result)

    else:
        result.errors.append(
            "Unrecognized identifier format. "
            "Enter a 21-character CIN or an LLPIN in AAA-1234 format."
        )

    return result


def validate_batch(
    text: str,
    *,
    current_year: int | None = None,
) -> BatchResult:
    """Validate multiple identifiers while preserving input line order."""

    batch = BatchResult()

    # Reject oversized input instead of silently truncating it.
    if len(text) > MAX_INPUT_LENGTH:
        batch.errors.append(
            f"Input cannot exceed {MAX_INPUT_LENGTH:,} characters."
        )
        return batch

    # Support Windows, Linux and older Mac newline formats.
    raw_lines = re.split(r"\r\n|\r|\n", text)

    entries = [
        (line_number, line)
        for line_number, line in enumerate(raw_lines, start=1)
        if line.strip()
    ]

    if not entries:
        batch.errors.append(
            "Please enter at least one CIN or LLPIN."
        )
        return batch

    if len(entries) > MAX_BATCH_SIZE:
        batch.errors.append(
            f"Maximum {MAX_BATCH_SIZE} identifiers are allowed per batch. "
            f"Received {len(entries)}."
        )
        return batch

    year_limit = (
        current_year if current_year is not None
        else date.today().year
    )

    # Map normalized identifiers to their first appearance.
    seen: dict[str, int] = {}

    for line_number, line in entries:

        result = validate_identifier(
            line,
            line_number=line_number,
            current_year=year_limit,
        )

        # Duplicate detection does not change structural validity.
        if result.normalized in seen:
            result.duplicate_of = seen[result.normalized]

            result.warnings.append(
                f"Duplicate identifier. First appeared on "
                f"line {result.duplicate_of}."
            )
        else:
            seen[result.normalized] = line_number

        batch.results.append(result)

    return batch