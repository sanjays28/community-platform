# Bank reconciliation and matching rules

Status: Draft. Starting weights are assumptions to tune with pilot bank statements.
Requirements: FIN-08, FIN-09, FIN-11. Full design: `docs/03-engineering/architecture-spec-v1.md` section 11.4.

## 1. Import

1. Treasurer uploads a CSV or Excel statement for one bank account (PDF parsing is wave 2).
2. The file is stored with its hash; an identical file already imported is rejected.
3. The importer detects the bank format (HDFC, ICICI, SBI, Canara, Axis, Kotak, Union Bank of India first) or asks the treasurer to map columns once; the mapping is saved per bank account.
4. Each row becomes a `fin_statement_line`: value date, narration, debit or credit amount in paise, balance, reference. Any row that fails validation is listed in an error report; nothing is skipped silently.
5. Duplicate protection: `(society_id, bank_account_id, value_date, amount_paise, reference_or_narration_hash)` must be unique.

## 2. Narration parsing

Extract, when present: UPI reference number (12 digits), payer VPA (`name@bank`), IMPS or NEFT reference, cheque number, payer name, and a unit token (patterns such as `A-402`, `A402`, `T2 1104`, configurable per society). Each bank parser has sample-based tests.

## 3. Candidate generation (credit lines only)

For each credit line, find:

- payment claims awaiting verification with amount within Rs 1 and paid date within 7 days;
- gateway payments awaiting settlement (for settlement matching, P-16);
- units whose open invoices total the line amount, or whose single open invoice equals it;
- units linked by a remembered rule (payer VPA or account number seen before for that unit).

## 4. Scoring

| Signal | Points |
| --- | --- |
| Reference equals a claim's reference | 50 |
| Remembered rule matches payer VPA or account | 40 |
| Amount exactly equals claim amount, or the unit's total outstanding, or one open invoice | 40 |
| Unit token found in narration and matches the candidate unit | 30 |
| Value date within 3 days of the claim date | 10 |
| Payer name similar to the unit's billing party (similarity of 0.8 or more) | 10 |
| Amount differs from claim by more than Rs 1 | minus 30 |

Bands: **high** 80 or more, **medium** 50 to 79, **low** below 50.

## 5. Decisions

| Situation | Result |
| --- | --- |
| One high candidate, society enabled auto-verify (off by default; turning it on is a settings change with step-up that notifies all officers), amount at or below both the auto-verify limit and the single-officer limit | Verified automatically (P-11, then P-14); shown in "auto-matched today" for review |
| One high candidate otherwise, or any medium candidate | Review queue, with the reasons and points shown |
| Two or more candidates within 10 points of each other | Review queue, never automatic |
| No candidate or only low ones | Unidentified credit (P-18, suspense), aged on the dashboard |
| Debit lines | Matched to vendor payments (P-31) or listed for the treasurer; never auto-posted in wave 1 |

Accepting a match in the review queue creates evidence, verification, payment, journal entry and allocation in one transaction when the amount is within the single-officer limit. Above it, the line waits in `pending_confirmation` until a different officer confirms (section 8). Rejecting records the reason.

## 6. Learning

Every manual match offers "remember this payer for this unit". Remembered rules are listed in settings and can be disabled. Nothing is learned silently.

## 7. Acceptance target

On pilot data, at least 90% of credit lines that carry a UPI reference or unit token are matched to the correct unit without manual search (BRD FIN-09 user story). Measure and report this rate per import.

## 8. Imported statements are untrusted evidence (founder decision FD-5)

An uploaded statement is a file an officer gives us. It may be genuine, edited or invented. Matching only proposes payments, and the controls below make sure money recorded from a statement is checked by someone other than the person who supplied it. A running-balance check is kept as a sanity check, but it **does not prove authenticity**: an invented file can have consistent balances.

| Control | Rule | Default (society setting, configurable) |
| --- | --- | --- |
| Continuity check | On import, each line's balance must equal the previous balance plus credit minus debit. Failures are listed and the import is flagged (`continuity_ok = false`), not silently accepted | Always on |
| Auto-verify | Off by default. When a society turns it on (settings change with step-up, all officers notified), it applies only up to the lower of the auto-verify limit and the single-officer limit | Off; limit Rs 10,000 when turned on |
| Single-officer limit | One officer may accept a match (or identify a suspense item) up to this amount. Above it, a different holder of `fin.statement.attest` must confirm before a payment exists | Rs 25,000 per line |
| Independent attestation | For every import, a different officer from the importer attests within the attestation period. They read the closing balance and date from the bank's own channel (net banking, passbook, a statement issued by the bank, or a branch letter) and enter it **without being shown ours**. The system compares it with the file's closing balance and with the ledger balance of that bank account on that date | Within 7 days of import |
| Mismatch | Severity 1 alert to every officer and the auditor role; the import and every payment created from it are flagged in A-25 and the dashboard; period close is blocked. Corrections follow the normal reversal rules after review; nothing is deleted or changed in place | n/a |
| Overdue attestation | Daily reminder to officers from day 3; the dashboard shows "Statement not attested"; period close is blocked | n/a |
| Bank tie-out | A nightly invariant: for each bank account with an attested statement, the ledger balance on the attested date equals the attested closing balance | Always on |

Independent sources of money evidence do not need attestation:

- gateway payments, which are confirmed with the provider using the society's credentials;
- bank API credits (FIN-39, wave 2), which come from the bank.

Cash and cheques keep the existing cash maker-checker limit.

**Residual risk, accepted knowingly:** two officers who collude can attest a false balance. Open Books, the auditor role and the annual audit are the remaining controls (threat model T22).

These defaults are starting assumptions to tune with pilot data. They are recorded as founder decision D-14 in `docs/02-business/35-open-questions-decisions.md`.
