
# Validation Rules and Research References

## Scope

Identifier Desk performs deterministic structural validation of CINs and LLPINs.

It does not confirm registration, ownership, current listing status, or active company status through a live MCA database.

## CIN Structure

A CIN consists of 21 alphanumeric characters.

| Position | Length | Segment | Supported rule |
|---|---:|---|---|
| 1 | 1 | Listing status | L or U |
| 2–6 | 5 | Industry code | Five ASCII digits |
| 7–8 | 2 | State/ROC code | Recognized reference code |
| 9–12 | 4 | Incorporation year | Four digits, positive, not in the future |
| 13–15 | 3 | Company classification | Recognized reference code |
| 16–21 | 6 | Registration number | Six ASCII digits |

The industry and registration numbers are retained as strings to preserve leading zeros.

## Company Classification

Supported classification codes are:

| Code | Meaning |
|---|---|
| PLC | Public Limited Company |
| PTC | Private Limited Company |
| OPC | One Person Company |
| NPL | Not-for-Profit Licensed Company |
| GOI | Central Government Company |
| SGC | State Government Company |
| FTC | Private Limited Foreign Company Incorporated in India |
| FLC | Public Limited Foreign Company Incorporated in India |
| ULL | Public Unlimited Liability Company |
| ULT | Private Unlimited Liability Company |
| GAP | Public Guarantee and Association Company |
| GAT | Private Guarantee and Association Company |

Classification labels follow the Government of India's Annual Survey of Industries manual, supplemented by documented OPC examples.

Some commercial sources disagree about the meanings of uncommon codes, particularly FLC. The government manual is preferred for this application.

## State and ROC Jurisdictions

CIN jurisdiction codes are not necessarily identical to vehicle registration, ISO, GST, or general statistical reporting codes.

Examples observed in company records include:

| CIN code | Region |
|---|---|
| CT | Chhattisgarh |
| OR | Odisha |
| TG | Telangana |
| UR | Uttarakhand |
| DN | Dadra and Nagar Haveli |
| DD | Daman and Diu |
| PN | Maharashtra — Pune |
| TZ | Tamil Nadu — Coimbatore |

The complete supported mapping is stored in core/constants.py.

### Provisional Codes

The following codes are supported based on secondary corporate-data evidence:

- LH — Ladakh
- MR — Maharashtra, Mumbai II
- ME — Maharashtra, Nagpur
- DC — Delhi, Delhi II
- WR — West Bengal, Kolkata II
- UW — Uttar Pradesh, Uttar Pradesh II

These codes produce an explicit warning rather than being presented as independently confirmed by an exhaustive official MCA specification.

MCA's 2026 registrar restructuring supports the existence of the newer ROC offices, but does not independently establish every corresponding CIN code in this list.

### Unknown Codes

Unknown state or company classification codes are reported as unsupported by this checker.

This does not imply that MCA could never issue such a code.

## Incorporation Year

The year must contain four ASCII digits.

Year 0000 and future years are rejected.

Years before 1857 produce warnings rather than automatic rejection. This threshold is an application-level caution based on historical registration examples, not an official minimum incorporation year.

## LLPIN Structure

The supported LLPIN format consists of:

- Three English alphabetic characters.
- One hyphen at position four.
- Four ASCII numeric digits.

Example: AAA-1234

LLPIN prefixes are not interpreted as state, listing status, or incorporation year.

No unsupported restrictions on numeric ranges are imposed.

## Input Handling

| Input case | Application behaviour |
|---|---|
| Surrounding whitespace | Removed |
| Lowercase ASCII letters | Converted to uppercase |
| Empty lines | Ignored |
| Empty batch | Batch-level error |
| Internal whitespace | Rejected |
| Non-ASCII characters | Rejected |
| Comma, semicolon or pipe separation | Rejected |
| Duplicate identifiers | Retained and flagged |
| Incorrect segment values | Specific error |
| Unsupported codes | Error with verification guidance |

## Application Limits

The checker supports:

- Up to 500 non-empty identifiers per batch.
- Up to 50,000 input characters.
- Up to a 1 MiB HTTP request.

These are application resource-management decisions, not MCA restrictions.

## Research References

### Primary and Government Sources

1. Ministry of Statistics and Programme Implementation — Annual Survey of Industries Manual 2021–22, section 3.3.3.

   https://mospi.gov.in/sites/default/files/publication_reports/ASI/ASI_Manual_2021-22.pdf

   Used for the CIN structure and classification meanings.

2. Ministry of Corporate Affairs — Historical company records through 1980.

   https://www.mca.gov.in/Ministry/pdf/llpreg_1980.pdf

   Used to verify historical incorporation years.

3. Ministry of Corporate Affairs — LLP registrations during 2012.

   https://www.mca.gov.in/Ministry/pdf/List%20of%20LLPs-2012.pdf

   Used to verify LLPIN examples and structure.

4. Gazette of India — July 8, 2023.

   https://egazette.gov.in/WriteReadData/2023/247131.pdf

   Contains CINs with the OPC classification.

5. Ministry of Corporate Affairs — Registrar of Companies.

   https://www.mca.gov.in/content/mca/global/en/contact-us/roc.html

   Used for current registrar jurisdictions.

6. Ministry of Corporate Affairs — Company Master Data.

   https://data.gov.in/catalog/company-master-data

   Official reference for company registration and master-data information.

### Jurisdiction Evidence

- Chhattisgarh State Power Distribution Company, Form MGT-7:
  https://cspdcl.co.in/cseb/pdfs/Investors/ANNUALRETURNS/CSPDCL_AR_2024-25.pdf
- Uttarakhand Power Corporation:
  https://upcl.uk.gov.in/contact-us/
- MCA company notice containing Telangana CINs:
  https://www.mca.gov.in/Ministry/pdf/STK5ListOfCOSearchable.pdf
- Pune jurisdiction example published by PNGRB:
  https://www.pngrb.gov.in/pdf/public-notice/CM13062016.pdf
- Coimbatore jurisdiction example published by SEBI:
  https://www.sebi.gov.in/sebi_data/attachdocs/1287469544689.pdf

### Secondary Evidence

- Reported CIN jurisdiction codes for newly registered companies:
  https://dev.to/datadaemon/how-many-companies-were-registered-in-india-in-october-2026-17622-new-companies-by-state-type-2h9b
- For conventional CIN reference mappings:
  https://ofinlegal.com/tools-calculators/cin-llpin-lookup/

## Research Limitation

A single comprehensive, authoritative specification covering all historical and newly introduced CIN codes was not identified during research.

The mappings are therefore maintained as an extensible reference dictionary, with provisional codes explicitly distinguished.

Official MCA records remain the authoritative source for registration verification.
