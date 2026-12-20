
import argparse
from decimal import Decimal
from pathlib import Path
from parser_core import make_template, parse_line


def read_records(text):
    template = None
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#template:"):
            template = make_template(line.split(":", 1)[1].strip())
        else:
            rows.append(parse_line(line, template))
    return rows


def format_row(index, row):
    amount = "???" if row["amount"] is None else f'{row["amount"]:.2f}'
    code = row["code"] or "???"
    value = "INVALID" if row["kgs"] is None else f'{row["kgs"]:,.2f} KGS'
    line = f'{index}. [{row["kind"]}] | Amount: {amount} {code} ({value}) | Note: {row["note"]}'
    if row["warning"]:
        line += f' [Warning: {row["warning"]}]'
    return line


def totals(rows):
    income = Decimal("0")
    expense = Decimal("0")
    skipped = 0
    for row in rows:
        if row["warning"]:
            skipped += 1
        elif row["kind"] == "INCOME":
            income += row["kgs"]
        else:
            expense += row["kgs"]
    return income, expense, skipped


def report(text):
    rows = read_records(text)
    lines = ["=== PARSED TRANSACTIONS ==="]
    for i, row in enumerate(rows, 1):
        lines.append(format_row(i, row))
    income, expense, skipped = totals(rows)
    lines.extend(["", "=== FINANCIAL SUMMARY (Base: KGS) ===",
                  f"Total Income: {income:,.2f} KGS",
                  f"Total Outcome: {expense:,.2f} KGS",
                  f"Net Balance: {income - expense:+,.2f} KGS",
                  f"Skipped/Flagged Entries: {skipped}"])
    return "\n".join(lines) + "\n"


def run(source, target):
    if source.resolve() == target.resolve():
        raise ValueError("Choose different input and output files")
    result = report(source.read_text(encoding="utf-8-sig"))
    target.write_text(result, encoding="utf-8")
    return result


def main():
    cli = argparse.ArgumentParser(description="Convert transaction notes to KGS")
    cli.add_argument("source", nargs="?", type=Path, default=Path("input.txt"))
    cli.add_argument("target", nargs="?", type=Path, default=Path("output.txt"))
    args = cli.parse_args()
    try:
        print(run(args.source, args.target), end="")
    except (OSError, ValueError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
