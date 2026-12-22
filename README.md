# Income and Expense

**[Watch Presentation (1:34)](https://drive.google.com/file/d/1klJ8toxaOmJBeQBTMcTRxeM6NlZsAcwA/view)** · **[Download PowerPoint (.pptx)](https://github.com/sky1ntrex/income-expense/raw/refs/heads/main/docs/Python_Presentation.pptx)**

[Google Drive folder](https://drive.google.com/drive/folders/1D5AKfwNztN2HL_PvlT4d8qs3b8Tdefu4) · [20-minute walkthrough](https://drive.google.com/file/d/1zJsrXrWvfWT1UyeNxlJ9NKRjrhD2OC8U/view) · [31-second terminal demo](https://drive.google.com/file/d/1fHoIWYI4DNyHu4v0eaxXcUCVdlbnfs8T/view)

Screenshots: [Input](https://drive.google.com/file/d/1Md-xMNTIIsvIJo2ywdQnvynXgN45L-11/view) · [Template](https://drive.google.com/file/d/1jw-jvsFmI75N0X5eGQ7w8z1MG4IUcB0t/view) · [Report](https://drive.google.com/file/d/1i9Mci1Nkaz4SJFHIW3mIDAFXFtRsw1nP/view) · [Test results](https://drive.google.com/file/d/1UfmpOcL37WU-roa7QqisY5B4R1W3FYQY/view)

Original files on GitHub: [Presentation](docs/Python_Presentation.pptx) · [20-minute walkthrough](docs/walkthrough.mp4) · [Terminal recording](docs/live.mp4)

This Python project turns short notes, receipts and payment messages into a report in Kyrgyz som. It keeps uncertain records visible and leaves them out of the balance. The walkthrough uses AI-generated Russian narration and recorded program output. The short demo replays the actual terminal session at its original pace.

## Quick start

Use Python 3.9 or later. The standard library is sufficient. Open a terminal in the folder containing main.py.

~~~sh
python main.py
python check.py
python main.py tests/input_12.txt result.txt
~~~

The first command reads input.txt and replaces output.txt. The second runs all saved tests. The third writes a separate report for the template example. Use UTF-8 text, one transaction per line. Keep a copy of any output you need before rerunning. Use fictional transactions in a public repository.

## Sample run

The seven sample messages yield 158,000.00 KGS in income and 6,391.50 KGS in expenses. Subtracting expenses gives +151,608.50 KGS. Transfer 100 lacks a currency and direction, so it counts as one flagged entry.

[![Sample report](docs/report.png)](https://drive.google.com/file/d/1i9Mci1Nkaz4SJFHIW3mIDAFXFtRsw1nP/view)

## Design and algorithms

- main.py manages files, template headers and reports. A list keeps the rows in input order. Each row is a dictionary containing amount, code, kind, note, kgs and warning.
- parser_core.py matches currencies with regular expressions and maps aliases to codes. A set collects distinct currency codes. The parser looks for one amount, then compares words with sets of income and expense keywords. Conflicting signals give UNKNOWN. A missing note becomes Uncategorized.
- Decimal converts each valid amount and rounds half up to 0.01 KGS. The totals function skips each flagged row exactly once. A valid zero remains distinct from a missing amount.
- check.py writes actual results to a temporary directory and compares them with the complete saved reports. It prints a line diff if a check fails.

## Currency settings

The RATES dictionary holds fixed classroom examples in KGS per unit. USD uses 87 and EUR uses 95 to reproduce the assignment. KGS uses 1. RUB uses an illustrative 1 because the sample gives no ruble rate. These values do not track market rates. Changing them changes the expected test results.

## Templates

Put a header before a group of messages. Include each field once and separate fields with spaces or punctuation. The rule stays active until another header. A line that does not match falls back to free text.

~~~text
#template: [TYPE] [AMOUNT] [CURRENCY] - [NOTE]
Income 20 USD - Bonus 2026
#template: [NOTE] | [CURRENCY] | [AMOUNT] | [TYPE]
Room 12 | EUR | 3 | spent
~~~

The second template keeps 12 in the note and treats 3 as the price. A malformed header stops the run with a configuration error. A malformed transaction produces a warning and processing continues.

## Test coverage

Cases 01–05 check the supplied example, word order and missing fields. Cases 06–10 cover damaged amounts, symbols, decimal conventions, conflicting directions and empty input. Cases 11–16 check templates, Cyrillic text, ambiguous records, small amounts and a balanced report.

[![Test runner](docs/tests.png)](https://drive.google.com/file/d/1UfmpOcL37WU-roa7QqisY5B4R1W3FYQY/view)

## Limits and improvements

Free text works best with one amount per message. Use templates for dates, room numbers or IDs. A single separator followed by three digits means thousands. The parser recognizes a limited vocabulary and does not infer refunds from context. A sign can be mistaken for punctuation. Future work could add bank-specific templates, date-aware rates and optional duplicate detection.

