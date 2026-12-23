"""Structured results for individual and batch identifier validation."""

from dataclasses import dataclass, field
from typing import Literal


IdentifierType = Literal["CIN", "LLPIN", "Unknown"]


@dataclass
class ValidationResult:
    """Result of validating a single identifier."""

    original: str
    normalized: str
    line_number: int

    identifier_type: IdentifierType = "Unknown"

    listing_status: str | None = None
    industry_code: str | None = None

    state_code: str | None = None
    state: str | None = None
    roc_jurisdiction: str | None = None

    incorporation_year: int | None = None

    company_type_code: str | None = None
    company_type: str | None = None

    registration_number: str | None = None

    llpin_prefix: str | None = None
    llpin_sequence: str | None = None

    duplicate_of: int | None = None

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        """Return whether the identifier passed supported validation rules."""
        return (
            self.identifier_type in ("CIN", "LLPIN")
            and not self.errors
        )

    @property
    def entity_type(self) -> str | None:
        """Return the entity category inferred from the identifier format."""
        if self.identifier_type == "CIN":
            return "Company"

        if self.identifier_type == "LLPIN":
            return "Limited Liability Partnership"

        return None

    @property
    def is_duplicate(self) -> bool:
        """Return whether an identifier appeared on an earlier input line."""
        return self.duplicate_of is not None


@dataclass
class BatchResult:
    """Result of validating multiple identifiers."""

    results: list[ValidationResult] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def total_count(self) -> int:
        return len(self.results)

    @property
    def valid_count(self) -> int:
        return sum(result.valid for result in self.results)

    @property
    def invalid_count(self) -> int:
        return self.total_count - self.valid_count

    @property
    def duplicate_count(self) -> int:
        return sum(result.is_duplicate for result in self.results)