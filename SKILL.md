---
name: bank-reconciliation
description: Use to reconcile a bank statement to the bank ledger for a period: match by amount, date and reference, categorise unmatched items and prove the difference is £0.00 or flag it.
---

# Bank reconciliation

## 1. Purpose
Prove that the bank balance in the ledger agrees to the bank statement, and explain every difference. Use it monthly for each bank account (and weekly for busy accounts).

## 2. Inputs
- `bank_statement.csv`: `date, reference, description, amount` (receipts positive, payments negative).
- `ledger_bank.csv`: same columns, taken from the bank account in the ledger for the same period.
- Opening balance per the statement and per the ledger, and the period end date.
- Source of truth for the closing balance: the bank's own statement, not a screenshot of the bank feed.

## 3. Steps
1. Confirm both files cover the same dates and the same account. Stop and ask if not.
2. Check the statement opening balance equals last month's reconciled closing balance.
3. Run the matching script (see below). It matches in three passes:
   1. amount equal, date within ±3 days, reference equal (exact match);
   2. reference equal but amount differs (keying error);
   3. amount equal, date within ±3 days, reference blank or different (probable match, user confirms).
4. Categorise every item left over (see Flags).
5. Build the reconciliation statement: bank balance, add/less timing items, adjusted bank; ledger balance, add/less missing entries and errors, adjusted ledger.
6. Compare adjusted bank to adjusted ledger. The difference must be £0.00.
7. Draft (do not post) journals for missing entries and error corrections.

```
python scripts/reconcile.py bank_statement.csv ledger_bank.csv --bank-opening 20000.00 --ledger-opening 20000.00 --period-end 2026-10-31 --bank-closing 22690.40 --out recon_output
```
`--bank-closing` is the closing balance printed on the bank's statement. The script exits with code 2 if the difference is not £0.00 or the statement lines do not add to that printed balance.

## 4. Checks
- Statement closing balance printed by the bank = opening + sum of lines (to the penny). This is the independent check; the reconciliation difference alone is zero by construction when both opening balances agree.
- Opening balances: bank opening and ledger opening each equal last month's reconciled closing figures.
- Every line on both sides is either matched or categorised; none are dropped.
- A line is used in one match only.
- Adjusted bank balance = adjusted ledger balance. Any non-zero difference is a **mismatch**: report it, do not plug it.
- Unmatched ledger items older than 5 days before period end are "investigate", not "timing".

## 5. Flags
Report exceptions in this table:

| Item | Amount | Reason | Suggested action |
|---|---:|---|---|
| Missing entry | on bank, not in ledger | Bank charges, interest, unrecorded receipt | Draft journal for approval |
| Error | bank minus ledger | Same reference, different amount | Check source document, correct after sign-off |
| Timing | on ledger, not on bank | Unpresented cheque, deposit in transit | Expect on next statement; re-check then |
| Probable match | matched amount | Reference differs | User confirms the pairing |
| Investigate | old unmatched ledger item | Stale or duplicate entry | Confirm still valid |

Never change a ledger entry, delete a line or force a match to make the difference disappear.

## 6. Sign-off point
Stop after presenting the reconciliation statement, the exceptions table and the drafted journals. Wait for the user to approve before anything is posted to the ledger. Mark the period as reconciled only on their confirmation.

## 7. Output
- `reconciliation.md`: the reconciliation statement with the difference.
- `matched.csv`: every matched pair and how it matched.
- `exceptions.csv`: the flags table above.
- Draft journals as a table (account, debit, credit, narrative), marked "draft, not posted".
