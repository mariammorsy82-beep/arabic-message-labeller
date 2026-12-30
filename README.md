# Arabic message labelling tool (Python)

Labels a set of Arabic messages into categories and exports the result to CSV. It is a small, honest annotation tool: a rule engine suggests a label for each message, a person can change any label by hand, and every row records which happened.

I wrote it as my data-annotation artefact.

## What it does

- Reads messages from a CSV with `id` and `text` columns.
- Labels each one as `complaint`, `request`, `question`, `praise`, `spam` or `other`.
- `--review` lets a person accept or change every suggestion, and records the change.
- Writes a CSV with `id`, `text`, `label`, `method` (`auto` or `manual`), `matched_keyword` and `note`.
- Prints a table and the count per category, so class balance is visible at a glance.

## How to run

Needs Python 3.8 or newer. Standard library only.

```bash
python3 labeller.py                        # label data/messages.csv automatically
python3 labeller.py --review               # check and correct every label by hand
python3 labeller.py --input my.csv --output out/my_labelled.csv
```

## How the labelling works

`KEYWORDS` is a dict of category to keywords. Rules are checked in a fixed order, first match wins:

1. `spam` first, so an advert full of "مجانا" and "اضغط" is never filed as anything else;
2. `complaint`, because "ممكن تصلحوا ده" is a complaint even though it starts like a request;
3. `request`, then `question`, then `praise`;
4. `other` when nothing matches.

Before matching, both the message and the keywords are normalised: diacritics removed, `أ إ آ` folded to `ا`, `ى` to `ي`, `ة` to `ه`. That means "بايظة" and "بايظه" are the same word to the rules, and a keyword only has to be written once.

A single-word keyword matches a whole word, not a fragment, so "كام" (how much) does not fire inside "كامل" (complete). A keyword with a space is matched inside the message as a phrase. The Arabic question mark `؟` is a rule by itself.

## The guideline

The categories, the decision order, and how to handle the unclear cases are written in [LABELLING_GUIDELINE.md](LABELLING_GUIDELINE.md). That file is the part that matters for a real annotation job: two people labelling the same messages should end up with the same labels.

## Real output

The 22 sample messages in `data/messages.csv`:

```
id   label      method  rule           message
1    complaint  auto    مش شغال        مش شغال عندي التطبيق من امبارح ومش عارف ا...
2    question   auto    ازاي           ازاي اقدر اغير كلمة السر
3    praise     auto    شكرا           شكرا جدا على المساعدة ربنا يكرمك
4    request    auto    ممكن           ممكن تبعتلي رابط التسجيل لو سمحت
5    spam       auto    اربح           اربح ايفون جديد مجانا اضغط على الرابط
6    complaint  auto    اتأخر          الطلب اتأخر اسبوع ومحدش رد عليا
7    question   auto    كام            المحاضرة بكرة الساعة كام
8    praise     auto    ممتازة         الخدمة ممتازة والتوصيل كان سريع
9    request    auto    محتاج          محتاج اعرف مواعيد العمل
10   spam       auto    خصم            عرض خاص خصم خمسين في المية اشترك الان
11   complaint  auto    مكسور          المنتج وصل مكسور والكرتونة بايظة
12   question   auto    هل             هل فيه فرع في بنها
13   praise     auto    برافو          برافو عليكم الفريق محترم جدا
14   request    auto    عايز           عايز الغي الاشتراك بتاعي
15   complaint  auto    بطيء           النت بطيء جدا اليوم
16   question   auto    فين            فين مكان الاستلام
17   praise     auto    تسلم           تسلم ايدكم الطلب حلو اوي
18   spam       auto    مجانا          اضغط هنا وكسبت جائزة مجانا
19   question   auto    امتى           امتى هينزل التحديث الجديد
20   request    auto    لو سمحت        لو سمحت ابعتلي الفاتورة على الايميل
21   complaint  auto    اتأجل          الاجتماع اتأجل ومحدش قالنا
22   other      auto    -              الاجتماع بكرة الصبح في القاعة الكبيرة

counts: spam 3, complaint 5, request 4, question 5, praise 4, other 1
labelled automatically: 22, by hand: 0, total: 22

wrote out/labelled_messages.csv
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

13 tests: normalisation, each category, the rule order (spam beats question), the word-boundary rule ("كامل" must not match "كام"), the CSV round trip, and `--review` changing a label and marking it manual.

## Limitations

- **It is rule-based, not machine learning.** The rules are readable and predictable, but they miss any phrasing not in the keyword list.
- **No stemming.** Each keyword is matched as a whole word, so both "ممتاز" and "ممتازة" have to be listed. A stemmer would fix that.
- **No sarcasm, no context.** "شكرا على الخدمة الرائعة" after a complaint reads as praise here.
- **Dialect matters.** The keywords are Egyptian colloquial, which is how the sample is written. Gulf or Levantine phrasing would need its own keyword list.
- **One label per message.** Multi-issue messages get the first category that matches.
- The 22 sample messages were written by me as a starter set, not collected from real users.

## Files

```
labeller.py                  the tool
LABELLING_GUIDELINE.md       the annotation guideline
data/messages.csv            22 sample messages
tests/test_labeller.py       13 tests
```
