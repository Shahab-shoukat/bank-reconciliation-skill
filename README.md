# bank-reconciliation

Matches a bank statement to the bank ledger (amount, date ±3 days, reference), categorises unmatched items and proves the difference is £0.00.

Part of the Finance Ops Skills Pack. Sample data is synthetic and the company is fictional.

## Principles

1. Every number is checked against its source (bank statement, ledger, trial balance, tax portal).
2. Anything that does not match is flagged to you, never silently fixed.
3. Nothing is posted, paid, filed or sent without your sign-off.

## How to use it
**1. Get it.** Click the green **Code** button, then **Download ZIP** and unzip it, or run `git clone`.

**2. Choose where to use it.**
- **Claude Project (easiest):** create a Project, upload `SKILL.md` as project knowledge (and the file in `scripts/` if code execution is on), then ask in plain words.
- **Claude Code:** copy this folder to `~/.claude/skills/bank-reconciliation/` (all projects) or `<your project>/.claude/skills/bank-reconciliation/` (one project). The folder must be named `bank-reconciliation` and contain `SKILL.md`. Claude uses it automatically when you ask for the task.
- **Claude app skills upload:** zip the folder so `bank-reconciliation/SKILL.md` is inside the zip, then upload it under Settings, Skills.

**3. Ask for the task.** Attach your files and try prompts like:
- "Reconcile this bank statement to my ledger for October. Opening balance on both is 20,000.00 and the statement closing balance is 22,690.40."
- "Which items are timing differences and which need a journal?"

**4. Review and approve.** The skill lists every mismatch in a table (item, amount, reason, suggested action) and stops at its sign-off point. Nothing is posted, paid, filed or sent until you approve it.

Python 3.9+ is needed to run the script yourself. It uses the standard library only, so there is nothing to install.

**Your data:** keep your files on your own machine and check every flag yourself. Tax and accounting treatment depends on your circumstances, so confirm judgements with a qualified adviser where needed.

## Try it on the sample data

The `examples/` folder holds fictional data for Northbridge Trading Ltd (October 2026). From this folder:

```
python scripts/reconcile.py examples/bank_statement.csv examples/ledger_bank.csv --bank-opening 20000.00 --ledger-opening 20000.00 --period-end 2026-10-31 --bank-closing 22690.40
```

## About the author
Financial Reporting Manager (AFA, ICMAP) with seven years in financial reporting, FP&A, month-end close, VAT and Power BI.
LinkedIn: https://www.linkedin.com/in/muhammad-shahab-shoukat/ | Upwork: https://www.upwork.com/freelancers/~016c3cb8c0e7b55967

## Disclaimer
This skill, its documentation and its sample data were generated with the help of AI and may contain mistakes. It is provided free, as it is, for general information only. It is not accounting, tax or financial advice, and the author accepts no liability for errors in the skill or its output. Check all figures and results yourself before relying on them.
