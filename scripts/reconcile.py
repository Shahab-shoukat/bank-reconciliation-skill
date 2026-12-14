#!/usr/bin/env python3
"""Match a bank statement to the bank ledger and prove the reconciliation.

Usage:
  python reconcile.py bank_statement.csv ledger_bank.csv \
      --bank-opening 20000.00 --ledger-opening 20000.00 --period-end 2026-10-31 \
      [--bank-closing 22690.40] [--out outdir]

CSV columns (both files): date (YYYY-MM-DD), reference, description, amount
(receipts positive, payments negative).

Nothing is changed in either file. Exceptions are written out for the user to review.
"""
import argparse, csv, os, sys
from datetime import date
from decimal import Decimal as D

TOLERANCE_DAYS = 3
TIMING_WINDOW_DAYS = 5   # ledger items this close to period end are treated as timing


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            rows.append({"line": i, "date": date.fromisoformat(r["date"].strip()),
                         "ref": r["reference"].strip().upper(), "desc": r["description"].strip(),
                         "amount": D(r["amount"].strip())})
    return rows


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser()
    a.add_argument("bank"); a.add_argument("ledger")
    a.add_argument("--bank-opening", required=True, type=D)
    a.add_argument("--ledger-opening", required=True, type=D)
    a.add_argument("--period-end", required=True, type=date.fromisoformat)
    a.add_argument("--bank-closing", type=D, help="closing balance printed on the statement")
    a.add_argument("--out", default="recon_output")
    args = a.parse_args()

    bank, ledger = load(args.bank), load(args.ledger)
    os.makedirs(args.out, exist_ok=True)
    used_b, used_l, matched, errors = set(), set(), [], []

    def candidates(b, need_amount, need_ref):
        for j, l in enumerate(ledger):
            if j in used_l:
                continue
            if need_amount and l["amount"] != b["amount"]:
                continue
            if need_ref and (not b["ref"] or l["ref"] != b["ref"]):
                continue
            if need_amount and abs((l["date"] - b["date"]).days) > TOLERANCE_DAYS:
                continue
            yield j, l

    # Pass 1: amount + date within tolerance + same reference
    # Pass 2: reference agrees but amount differs -> keyed in wrongly, needs review
    # Pass 3: amount + date agree, reference differs/blank -> probable match, confirm
    for pass_no in (1, 2, 3):
        for i, b in enumerate(bank):
            if i in used_b:
                continue
            if pass_no == 1:
                c = next(candidates(b, True, True), None)
            elif pass_no == 2:
                c = next(candidates(b, False, True), None)
            else:
                c = next(candidates(b, True, False), None)
            if not c:
                continue
            j, l = c
            used_b.add(i); used_l.add(j)
            if pass_no == 1:
                matched.append((b, l, "exact"))
            elif pass_no == 2:
                errors.append((b, l))
            else:
                matched.append((b, l, "probable - reference differs, confirm"))

    bank_only = [b for i, b in enumerate(bank) if i not in used_b]
    ledger_only = [l for j, l in enumerate(ledger) if j not in used_l]

    # Reconciliation proof
    bank_close = args.bank_opening + sum(b["amount"] for b in bank)
    ledger_close = args.ledger_opening + sum(l["amount"] for l in ledger)
    timing_total = sum(l["amount"] for l in ledger_only)           # on ledger, not yet on bank
    adj_bank = bank_close + timing_total
    missing_total = sum(b["amount"] for b in bank_only)           # on bank, not on ledger
    error_total = sum(b["amount"] - l["amount"] for b, l in errors)
    adj_ledger = ledger_close + missing_total + error_total
    diff = adj_bank - adj_ledger
    stmt_diff = (bank_close - args.bank_closing) if args.bank_closing is not None else D(0)

    flags = []
    for b in bank_only:
        flags.append([b["date"], b["ref"], b["desc"], b["amount"], "Missing entry",
                      "On bank, not in ledger - post after sign-off"])
    for b, l in errors:
        flags.append([b["date"], b["ref"], f"{b['desc']} (ledger {l['amount']})", b["amount"] - l["amount"],
                      "Error - amount differs", "Check source document; correct ledger after sign-off"])
    for l in ledger_only:
        days = (args.period_end - l["date"]).days
        kind = "Timing" if days <= TIMING_WINDOW_DAYS else "Investigate - old unmatched"
        flags.append([l["date"], l["ref"], l["desc"], l["amount"], kind,
                      "Expect on next statement" if kind == "Timing" else "Confirm still valid"])
    for b, l, how in matched:
        if how != "exact":
            flags.append([b["date"], b["ref"], b["desc"], b["amount"], "Probable match", how])

    with open(f"{args.out}/matched.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["bank_date", "ledger_date", "reference", "amount", "basis"])
        for b, l, how in matched:
            w.writerow([b["date"], l["date"], b["ref"], b["amount"], how])
    with open(f"{args.out}/exceptions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["date", "reference", "item", "amount", "reason", "suggested_action"])
        w.writerows(flags)

    lines = [
        "# Bank reconciliation", "",
        f"Period end: {args.period_end}", "",
        "| | £ |", "|---|---:|",
        f"| Balance per bank statement | {bank_close:,.2f} |",
        f"| Add/less: items on ledger not yet on bank (timing) | {timing_total:,.2f} |",
        f"| **Adjusted bank balance** | **{adj_bank:,.2f}** |",
        f"| Balance per ledger | {ledger_close:,.2f} |",
        f"| Add/less: items on bank not on ledger (missing entries) | {missing_total:,.2f} |",
        f"| Add/less: amount errors (bank less ledger) | {error_total:,.2f} |",
        f"| **Adjusted ledger balance** | **{adj_ledger:,.2f}** |",
        f"| **Difference** | **{diff:,.2f}** |", "",
        ("RECONCILED to £0.00" if diff == 0 and stmt_diff == 0
         else f"NOT RECONCILED - unexplained difference £{diff:,.2f}"
         + (f"; statement lines do not add to the printed closing balance by £{stmt_diff:,.2f}" if stmt_diff else "")), "",
        f"Matched: {len(matched)} | Amount errors: {len(errors)} | Bank only: {len(bank_only)} | Ledger only: {len(ledger_only)}",
    ]
    with open(f"{args.out}/reconciliation.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nFiles written to {args.out}/ (matched.csv, exceptions.csv, reconciliation.md)")
    sys.exit(0 if diff == 0 and stmt_diff == 0 else 2)


if __name__ == "__main__":
    main()
