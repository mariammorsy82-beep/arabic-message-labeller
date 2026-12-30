"""Arabic message labelling tool.

Reads a set of Arabic messages, labels each one with a category, and writes the
result to a CSV file that can be opened in Excel or loaded by a script.

Two ways to label:
  * automatic  - a small rule engine matches Arabic keywords for each category.
  * manual     - run with --review and type the label yourself. Your label wins.

The rules are deliberately simple and readable: a dictionary of category ->
keywords, checked in a fixed order. There is no machine learning here, and the
guideline says so.

Run it with:
    python3 labeller.py
    python3 labeller.py --review
    python3 labeller.py --input data/messages.csv --output out/labelled.csv
"""

import argparse
import csv
import re
import sys
import unicodedata

# The categories, in the order they are printed in the summary.
CATEGORIES = ("spam", "complaint", "request", "question", "praise", "other")

# Rules are checked in this order, first match wins. Spam is first so a message
# full of advertising words is never filed as something else; complaint comes
# before request because "ممكن تصلحوا ده" is a complaint, not a request.
RULE_ORDER = ("spam", "complaint", "request", "question", "praise")

# One keyword list per category. A phrase with a space is matched inside the
# message; a single word is matched against the message's words, so "ممكن"
# matches the word ممكن but not a word that merely contains those letters.
KEYWORDS = {
    "spam": ["اربح", "مجانا", "خصم", "عرض خاص", "اشترك", "اضغط", "جائزة", "كسبت"],
    "complaint": ["مش شغال", "اتأخر", "مكسور", "بايظة", "بطيء", "اتأجل",
                  "محدش رد", "مضايق", "سيء", "زحمة", "مش عارف"],
    "request": ["ممكن", "لو سمحت", "عايز", "محتاج", "ابعتلي", "ابعت", "ارجو"],
    "question": ["؟", "ازاي", "كام", "فين", "امتى", "هل", "ايه", "ليه", "كيف"],
    "praise": ["شكرا", "ممتاز", "ممتازة", "برافو", "تسلم", "حلو", "ربنا يكرمك"],
}

# Arabic diacritics and tatweel: not part of the word, so they are dropped.
DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")

# A word is a run of Arabic or Latin letters; "؟" (the Arabic question mark) is
# kept as a word of its own because it is a rule by itself.
WORD = re.compile(r"[\u0621-\u064Aa-zA-Z]+|؟")

# Spelling variants that should match each other. Folding them keeps the rule
# list short: only one spelling of each keyword has to be written.
FOLDS = (
    ("\u0623", "\u0627"),  # أ -> ا
    ("\u0625", "\u0627"),  # إ -> ا
    ("\u0622", "\u0627"),  # آ -> ا
    ("\u0649", "\u064A"),  # ى -> ي
    ("\u0629", "\u0647"),  # ة -> ه
)


def normalise(text):
    """Clean a message or a keyword so that spelling variants compare equal."""
    text = unicodedata.normalize("NFKC", text)
    text = DIACRITICS.sub("", text)
    for form, plain in FOLDS:
        text = text.replace(form, plain)
    return text


def label_message(text):
    """Label one message.

    Returns (label, matched_keyword). When no rule matches, the label is
    "other" and the keyword is an empty string.
    """
    cleaned = normalise(text)
    words = set(WORD.findall(cleaned))

    for category in RULE_ORDER:
        for keyword in KEYWORDS[category]:
            needle = normalise(keyword)
            if " " in needle:
                if needle in cleaned:
                    return category, keyword
            elif needle in words:
                return category, keyword
    return "other", ""


def read_messages(path):
    """Read a CSV with an id column and a text column."""
    messages = []
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "text" not in reader.fieldnames:
            raise ValueError("%s needs a header row with a 'text' column" % path)
        for row in reader:
            messages.append({"id": row.get("id", ""), "text": row["text"]})
    return messages


def label_all(messages):
    """Label every message automatically and return the output rows."""
    rows = []
    for message in messages:
        label, keyword = label_message(message["text"])
        rows.append({
            "id": message["id"],
            "text": message["text"],
            "label": label,
            "method": "auto",
            "matched_keyword": keyword,
            "note": "",
        })
    return rows


def review(rows, ask=input):
    """Show each automatic label and let the person change it.

    Enter keeps the automatic label, a category name replaces it, "q" stops
    the review and leaves the rest of the rows as they are.
    """
    print("Review mode: press Enter to keep the suggested label, type another")
    print("category to change it (%s), or q to stop." % ", ".join(CATEGORIES))
    print("")
    for position, row in enumerate(rows, start=1):
        print("%d/%d  %s" % (position, len(rows), row["text"]))
        print("      suggested: %s" % row["label"])
        answer = ask("      label: ").strip().lower()
        if answer == "q":
            print("stopped at message %d, the rest keep their automatic label" % position)
            break
        if answer and answer in CATEGORIES:
            row["label"] = answer
            row["method"] = "manual"
            row["matched_keyword"] = ""
        elif answer:
            print("      %r is not a category, keeping the suggestion" % answer)
        print("")
    return rows


def write_csv(path, rows):
    """Write the labelled rows, creating the folder if it does not exist."""
    import os
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    fields = ["id", "text", "label", "method", "matched_keyword", "note"]
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def print_summary(rows):
    """Print a short table and the counts per category."""
    print("%-4s %-10s %-7s %-14s %s" % ("id", "label", "method", "rule", "message"))
    for row in rows:
        message = row["text"]
        if len(message) > 44:
            message = message[:41] + "..."
        print("%-4s %-10s %-7s %-14s %s"
              % (row["id"], row["label"], row["method"], row["matched_keyword"] or "-", message))
    print("")
    counts = {category: 0 for category in CATEGORIES}
    for row in rows:
        counts[row["label"]] += 1
    print("counts: " + ", ".join("%s %d" % (category, counts[category]) for category in CATEGORIES))
    auto = sum(1 for row in rows if row["method"] == "auto")
    print("labelled automatically: %d, by hand: %d, total: %d" % (auto, len(rows) - auto, len(rows)))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Label Arabic messages and export them to CSV.")
    parser.add_argument("--input", default="data/messages.csv", help="input CSV with id and text columns")
    parser.add_argument("--output", default="out/labelled_messages.csv", help="where to write the labelled CSV")
    parser.add_argument("--review", action="store_true", help="check each automatic label by hand")
    args = parser.parse_args(argv)

    messages = read_messages(args.input)
    rows = label_all(messages)
    if args.review:
        rows = review(rows)

    print_summary(rows)
    write_csv(args.output, rows)
    print("")
    print("wrote %s" % args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
