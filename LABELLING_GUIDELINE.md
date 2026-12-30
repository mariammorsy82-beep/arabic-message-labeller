# Labelling guideline: Arabic customer messages

This is the written rule set for the labelling task. Two people following it should give the same message the same label. When they do not, the guideline is what gets fixed, not the person.

## The task

You get one message and you give it **one** label from the list below. You do not edit the message, translate it, or fix its spelling. If the message is unclear, label it `other` and write why in the `note` column.

## The categories

### complaint
The person is reporting something that went wrong, or that they are unhappy about. No request for action is needed for it to be a complaint.

- "الطلب اتأخر اسبوع ومحدش رد عليا"
- "المنتج وصل مكسور والكرتونة بايظة"

### request
The person is asking for an action: send me, cancel, change, book, call me back.

- "ممكن تبعتلي الفاتورة على الايميل"
- "عايز الغي الاشتراك بتاعي"

### question
The person wants information: when, where, how much, how, is there.

- "المحاضرة بكرة الساعة كام"
- "هل فيه فرع في بنها"

### praise
The person is thanking the company or saying something positive, with no problem attached.

- "شكرا جدا على المساعدة ربنا يكرمك"
- "الخدمة ممتازة والتوصيل كان سريع"

### spam
Advertising, a prize, a link to click, a discount that is not part of the conversation.

- "اربح ايفون جديد مجانا اضغط على الرابط"
- "عرض خاص خصم خمسين في المية اشترك الان"

### other
Nothing above fits: small talk, a message with no readable content, a message in another language, or a message you cannot understand well enough to label.

- "الاجتماع بكرة الصبح في القاعة الكبيرة"

## Decision order

A message often looks like two things at once. Check in this order and stop at the first match:

1. **spam.** If it is advertising, it is spam, even if it also contains a question or a "شكرا".
2. **complaint.** A problem is the strongest signal of intent. "ممكن تصلحوا الطلب" is a complaint, not a request, because the point is that something is broken.
3. **request.** An action is wanted and nothing is reported as broken.
4. **question.** Information is wanted and nothing is being asked for.
5. **praise.** Positive, with no problem and no request.
6. **other.**

## Edge cases

- **Two issues in one message.** Use the first issue and note the second in `note`. Do not split the row.
- **Complaint plus request.** Label `complaint` (rule 2). The request is how they want it fixed, not the reason they wrote.
- **Praise with a small problem.** "شكرا بس التوصيل اتأخر" is a `complaint`: the complaint decides the label.
- **Sarcasm.** "شكرا على الخدمة الرائعة" after a complaint is still praise as written. Rules and models cannot see tone, so we do not guess. If the sarcasm is explicit in the message, treat it as a complaint and say so in `note`.
- **Question marks.** A message with `؟` is not automatically a question: "هو انتو مش بتردوا ليه؟" is a complaint.
- **Links and adverts.** Any unsolicited advert is `spam`, even from a company we know.
- **Mixed Arabic and English.** Label by the Arabic meaning; the language is not the label.
- **Empty, unreadable, or a single emoji.** `other`, with a note.
- **When you are unsure.** `other` plus a note. A wrong label is worse than an honest "other", because a wrong label looks like a real answer.

## Recording rules

- One label per row, from the list, spelled exactly as written here (lower case).
- Never edit the `text` column. The original message is the evidence.
- `method` says `auto` when the tool suggested the label and `manual` when a person set it. Do not change `auto` to `manual` without changing the label.
- `matched_keyword` shows which rule fired. When you override an automatic label, clear it so the row does not claim a rule that no longer applies.
- Use `note` for anything a reader would need to reproduce your decision.

## Checking the labelling

- **Label the same 10 messages twice, a week apart.** If you disagree with yourself, the guideline is unclear, so fix the guideline.
- **Have a second person label 20 messages** and compare. Every disagreement is either a guideline gap or a mistake; both are worth a line in the guideline.
- **Watch the balance.** If 90% of messages come out as `complaint`, either the data really is like that or the rules are too loose.
