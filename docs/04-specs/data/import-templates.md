# Import templates

Status: Draft. CSV (UTF-8, comma) or XLSX (first sheet). Header row required, exact column names below, any order. Downloadable from `get_import_templates_kind`. Every row error is reported with row number, column and reason; nothing is skipped silently.

## units

| Column | Required | Format | Example |
| --- | --- | --- | --- |
| block | No | Text | Tower A |
| unit_no | Yes | Text, unique | A-101 |
| floor | No | Integer | 1 |
| unit_type | No (default flat) | flat, villa, shop, office, other | flat |
| bhk | No | Integer 0 to 10 | 2 |
| carpet_area_sqft | No | Number, 2 decimals | 650.50 |
| super_built_up_sqft | No | Number, 2 decimals | 905.00 |
| occupancy | No (default occupied) | occupied, vacant, rented, renovation | occupied |
| parking_count | No | Integer | 1 |

Blocks that do not exist are created.

## residents

| Column | Required | Format | Example |
| --- | --- | --- | --- |
| unit_no | Yes | Existing unit | A-101 |
| full_name | Yes | Text | Lakshmi Narayan |
| phone | Yes for owners | 10-digit Indian mobile, or +91 form | 9845012345 |
| email | No | Email | |
| relation | Yes | owner, co_owner, tenant, occupant | owner |
| is_billing_contact | No (default: owner yes) | yes, no | yes |
| language | No (default en) | en, kn, hi, ta, te, ml, mr, bn | kn |
| from_date | No (default import date) | YYYY-MM-DD or DD-MM-YYYY | 2024-06-01 |

## opening_balances

| Column | Required | Format | Example |
| --- | --- | --- | --- |
| category | Yes | unit_dues, unit_advance, bank, cash, fund, vendor_payable, other | unit_dues |
| unit_no | For unit categories | Existing unit | A-103 |
| account_code | For bank, cash, fund, other | Existing account code | 1101 |
| vendor_name | For vendor_payable | Existing vendor | SecureCo |
| amount | Yes | Rupees, 2 decimals, positive | 4500.00 |
| side | For other | debit, credit | debit |
| note | No | Text | Arrears till Oct 2026 |

## vendors

name (required), category, phone, email, gstin, pan, tds_rate_percent, tds_threshold, bank_account_no, ifsc.

## vehicles

unit_no (required), plate_no (required, normalised to upper case without spaces), kind (car, two_wheeler, other), sticker_no.

## Validation rules common to all

- Phone numbers normalised to E.164; invalid ones rejected.
- Amounts: rupees with at most two decimals; converted to paise exactly (no floating point); negative values rejected unless the column allows a side.
- Dates: ISO or DD-MM-YYYY; ambiguous formats rejected.
- Duplicate keys within the file or against existing records are errors, not silent merges.
- Maximum 10,000 rows per file in wave 1.
