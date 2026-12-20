import re
from decimal import Decimal, ROUND_HALF_UP

RATES = {"USD": Decimal("87"), "EUR": Decimal("95"),
         "KGS": Decimal("1"), "RUB": Decimal("1.00")}
ALIASES = {"$": "USD", "€": "EUR", "₽": "RUB", "сом": "KGS",
           "som": "KGS", "с.": "KGS", "c.": "KGS"}
for code in RATES:
    ALIASES[code.lower()] = code

CURRENCY = re.compile(r"[$€₽]|(?<![^\W\d_])(?:usd|eur|rub|kgs|som|сом|[сc]\.)(?![^\W\d_])", re.I)
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
IN = {"received", "salary", "bonus", "income", "earned", "получил", "зарплата"}
OUT = {"paid", "spent", "bought", "expense", "outcome", "потратил", "купил"}
ACTIONS = (IN | OUT) - {"salary", "bonus", "зарплата"}


def currency_code(text):
    return ALIASES.get(text.lower())


def read_amount(text):
    if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d{1,2})?", text):
        text = text.replace(",", "")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d{1,2})?", text):
        text = text.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d+([.,]\d{1,2})?", text):
        text = text.replace(",", ".")
    else:
        return None
    if len(text) > 20:
        return None
    return Decimal(text)


def direction(text):
    words = set(re.findall(r"[^\W\d_]+", text.lower()))
    plus = bool(words & IN) or "+" in text
    minus = bool(words & OUT) or bool(re.search(r"(?<!\w)-|-(?=\s*[\d$€₽])", text))
    if plus and minus:
        return "UNKNOWN", "Conflicting type"
    if plus:
        return "INCOME", ""
    if minus:
        return "EXPENSE", ""
    return "UNKNOWN", "Missing type"


def clean_note(text):
    keep = []
    for word in text.split():
        if word.lower().strip(".,:;") not in ACTIONS and word not in ("+", "-"):
            keep.append(word)
    note = " ".join(keep).strip(" +-,.:;|")
    note = re.sub(r"^for\s+", "", note, flags=re.I)
    return note or "Uncategorized"


def free_fields(text):
    codes = {currency_code(m.group()) for m in CURRENCY.finditer(text)}
    code = next(iter(codes)) if len(codes) == 1 else None
    rest = CURRENCY.sub(" ", text)
    numbers = NUMBER.findall(rest)
    amount = None
    if len(numbers) == 1 and not re.search(r"[^\W\d_]\d|\d[^\W\d_]|[.,]{2}\d|(?<!\d)[.,]\d", rest):
        amount = read_amount(numbers[0])
    kind, issue = direction(rest)
    note = clean_note(NUMBER.sub(" ", rest))
    return amount, code, kind, note, issue


def make_template(pattern):
    fields = {"TYPE": r"\S+", "AMOUNT": r"[+-]?[\d.,]+",
              "CURRENCY": r"[^\d\s]+?", "NOTE": r".+?"}
    parts = re.split(r"(\[[A-Z]+\])", pattern)
    if sorted(parts[1::2]) != sorted("[" + key + "]" for key in fields):
        raise ValueError("Use [TYPE], [AMOUNT], [CURRENCY] and [NOTE] once each")
    pieces = []
    for i, part in enumerate(parts):
        if i % 2:
            key = part[1:-1]
            pieces.append(f"(?P<{key}>{fields[key]})")
        else:
            pieces.append(re.escape(part).replace(r"\ ", r"\s+"))
    return re.compile("".join(pieces), re.I)


def template_fields(match):
    amount = match["AMOUNT"]
    sign = amount[0] if amount[0] in "+-" else ""
    kind, issue = direction(match["TYPE"] + " " + sign)
    return (read_amount(amount.lstrip("+-")), currency_code(match["CURRENCY"]),
            kind, match["NOTE"].strip(), issue)


def convert(amount, code):
    if amount is None or code is None:
        return None
    return (amount * RATES[code]).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def parse_line(text, template=None):
    match = template.fullmatch(text) if template else None
    fields = template_fields(match) if match else free_fields(text)
    amount, code, kind, note, issue = fields
    errors = []
    if amount is None:
        errors.append("Missing or invalid amount")
    if code is None:
        errors.append("Missing currency" if not re.search(r"\b[A-Z]{3}\b|[£¥]", text)
                      else "Invalid or ambiguous currency")
    if issue:
        errors.append(issue)
    warning = " & ".join(errors).replace("Missing currency & Missing type", "Missing currency & type")
    return dict(amount=amount, code=code, kind=kind, note=note,
                kgs=convert(amount, code), warning=warning)
