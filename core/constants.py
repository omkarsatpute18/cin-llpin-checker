"""Reference mappings and validation limits for CIN and LLPIN identifiers."""

CIN_LENGTH = 21
LLPIN_LENGTH = 8

# Application-level limits, not MCA restrictions.
MAX_BATCH_SIZE = 500
MAX_INPUT_LENGTH = 50_000

# Historical years below this threshold generate a warning, not an error.
EARLY_YEAR_WARNING_BEFORE = 1857


LISTING_STATUS_CODES: dict[str, str] = {
    "L": "Listed",
    "U": "Unlisted",
}


# State and Union Territory codes used in CINs.
# These differ from some general government reporting abbreviations.
STATE_CODES: dict[str, str] = {
    # States
    "AP": "Andhra Pradesh",
    "AR": "Arunachal Pradesh",
    "AS": "Assam",
    "BR": "Bihar",
    "CT": "Chhattisgarh",
    "GA": "Goa",
    "GJ": "Gujarat",
    "HR": "Haryana",
    "HP": "Himachal Pradesh",
    "JH": "Jharkhand",
    "KA": "Karnataka",
    "KL": "Kerala",
    "MP": "Madhya Pradesh",
    "MH": "Maharashtra",
    "MN": "Manipur",
    "ML": "Meghalaya",
    "MZ": "Mizoram",
    "NL": "Nagaland",
    "OR": "Odisha",
    "PB": "Punjab",
    "RJ": "Rajasthan",
    "SK": "Sikkim",
    "TN": "Tamil Nadu",
    "TG": "Telangana",
    "TR": "Tripura",
    "UR": "Uttarakhand",
    "UP": "Uttar Pradesh",
    "WB": "West Bengal",

    # Union Territories and historical jurisdiction codes
    "AN": "Andaman and Nicobar Islands",
    "CH": "Chandigarh",
    "DL": "Delhi",
    "JK": "Jammu and Kashmir",
    "DN": "Dadra and Nagar Haveli",
    "DD": "Daman and Diu",
    "LD": "Lakshadweep",
    "PY": "Puducherry",
    "LH": "Ladakh",

    # Additional registration jurisdiction codes
    "PN": "Maharashtra",
    "TZ": "Tamil Nadu",

    # Newer ROC codes reported in secondary data sources
    "MR": "Maharashtra",
    "ME": "Maharashtra",
    "DC": "Delhi",
    "WR": "West Bengal",
    "UW": "Uttar Pradesh",
}


# Human-readable jurisdiction details for non-standard state codes.
ROC_JURISDICTIONS: dict[str, str] = {
    "PN": "Pune",
    "TZ": "Coimbatore",
    "MR": "Mumbai II",
    "ME": "Nagpur",
    "DC": "Delhi II",
    "WR": "Kolkata II",
    "UW": "Uttar Pradesh II",
}


# Codes supported by secondary evidence but not independently
# confirmed against a comprehensive official MCA specification.
PROVISIONAL_STATE_CODES: frozenset[str] = frozenset({
    "LH",
    "MR",
    "ME",
    "DC",
    "WR",
    "UW",
})


COMPANY_TYPE_CODES: dict[str, str] = {
    "PLC": "Public Limited Company",
    "PTC": "Private Limited Company",
    "OPC": "One Person Company",
    "NPL": "Not-for-Profit Licensed Company",
    "GOI": "Central Government Company",
    "SGC": "State Government Company",
    "FTC": "Private Limited Foreign Company Incorporated in India",
    "FLC": "Public Limited Foreign Company Incorporated in India",
    "ULL": "Public Unlimited Liability Company",
    "ULT": "Private Unlimited Liability Company",
    "GAP": "Public Guarantee and Association Company",
    "GAT": "Private Guarantee and Association Company",
}