# Income and Expense

## A Python parser for transaction messages

How much remains in Kyrgyz som when a file mixes currencies and incomplete notes?

---

# Two notes describe the same expense

## Paid $50 lunch
Lunch 50 USD paid

Both lines describe a 50 USD expense. The parser reads the amount and currency wherever they appear. Each line counts as a separate transaction.

---

# How the parser builds a report

## main.py

read_records reads each line and passes the text to parse_line. The report keeps the original order.

## parser_core.py

The parser extracts four fields, checks for conflicts and converts the amount to KGS. Each row also carries a warning field.

---

# Currency conversion

## Coffee -4.50$

The minus sign marks an expense. The dollar sign selects the sample rate of 87 KGS per USD.

## 391.50 KGS

Python’s Decimal type keeps the arithmetic in base ten. The program rounds each conversion to two decimal places.

---

# Which entries count toward the balance?

## Transfer 100

The note gives no currency or direction. The report marks it UNKNOWN and excludes it from both totals.

## +500 USD

The amount, currency and direction are clear. The parser counts 43,500 KGS as income and labels the note Uncategorized.

---

# Custom templates keep numbers in notes

## Room 12, 3 EUR spent

In test 12, a template separates the room number from the amount. The parser keeps 12 in the note and converts 3 EUR to a 285 KGS expense.

---

# Six of seven entries affect the balance

## +151,608.50 KGS

The sample file contains 158,000 KGS in income and 6,391.50 KGS in expenses. The transfer without a currency or direction stays visible for review.

---

# All 16 file tests passed

## What the tests check

The runner compares each new report with a saved answer. Cases cover mixed currencies, conflicting signs, empty files and custom templates.

## Where the parser needs help

Free text with two numbers can confuse the parser. A template separates an amount from a room number or a date.
