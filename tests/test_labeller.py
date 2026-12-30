"""Tests for labeller.py.

Run them from the project folder with:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import labeller


class NormaliseTests(unittest.TestCase):
    def test_diacritics_are_removed(self):
        self.assertEqual(labeller.normalise("\u0634\u0643\u0631\u064b\u0627"),
                         "\u0634\u0643\u0631\u0627")

    def test_taa_marbuta_matches_haa(self):
        # بايظة and بايظه should be the same word for the rules.
        self.assertEqual(labeller.normalise("\u0628\u0627\u064a\u0638\u0629"),
                         labeller.normalise("\u0628\u0627\u064a\u0638\u0647"))


class LabelTests(unittest.TestCase):
    def test_spam_is_matched(self):
        label, keyword = labeller.label_message(
            "\u0627\u0631\u0628\u062d \u0627\u064a\u0641\u0648\u0646 \u0645\u062c\u0627\u0646\u0627")
        self.assertEqual(label, "spam")
        self.assertEqual(keyword, "\u0627\u0631\u0628\u062d")

    def test_complaint_phrase_is_matched(self):
        label, _ = labeller.label_message(
            "\u0627\u0644\u062a\u0637\u0628\u064a\u0642 \u0645\u0634 \u0634\u063a\u0627\u0644 \u0639\u0646\u062f\u064a")
        self.assertEqual(label, "complaint")

    def test_question_mark_alone_is_a_question(self):
        label, keyword = labeller.label_message("\u0643\u064a\u0641 \u062d\u0627\u0644\u0643\u061f")
        self.assertEqual(label, "question")
        self.assertEqual(keyword, "\u061f")

    def test_praise_is_matched(self):
        label, _ = labeller.label_message(
            "\u0634\u0643\u0631\u0627 \u062c\u062f\u0627 \u0639\u0644\u0649 \u0627\u0644\u0645\u0633\u0627\u0639\u062f\u0629")
        self.assertEqual(label, "praise")

    def test_request_is_matched(self):
        label, _ = labeller.label_message(
            "\u0645\u0645\u0643\u0646 \u062a\u0628\u0639\u062a\u0644\u064a \u0627\u0644\u0631\u0627\u0628\u0637")
        self.assertEqual(label, "request")

    def test_spam_wins_over_other_rules(self):
        # A message that is both spam and a question is filed as spam,
        # because spam is checked first.
        label, _ = labeller.label_message(
            "\u0627\u0636\u063a\u0637 \u0647\u0646\u0627 \u0648\u0627\u0631\u0628\u062d \u062c\u0627\u0626\u0632\u0629\u061f")
        self.assertEqual(label, "spam")

    def test_unknown_message_is_other(self):
        label, keyword = labeller.label_message(
            "\u0627\u0644\u0634\u0645\u0633 \u0637\u0627\u0644\u0639\u0629 \u0627\u0644\u0646\u0647\u0627\u0631\u062f\u0647")
        self.assertEqual(label, "other")
        self.assertEqual(keyword, "")

    def test_word_rule_does_not_match_inside_a_longer_word(self):
        # "كام" (how much) is a rule; "كامل" must not match it.
        label, _ = labeller.label_message("\u0627\u0644\u062a\u0642\u0631\u064a\u0631 \u0643\u0627\u0645\u0644")
        self.assertEqual(label, "other")


class CsvTests(unittest.TestCase):
    def test_write_and_read_back(self):
        rows = [{"id": "1", "text": "\u0634\u0643\u0631\u0627", "label": "praise",
                 "method": "auto", "matched_keyword": "\u0634\u0643\u0631\u0627", "note": ""}]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "out.csv")
            labeller.write_csv(path, rows)
            with open(path, encoding="utf-8") as handle:
                lines = handle.read().splitlines()
        self.assertEqual(lines[0], "id,text,label,method,matched_keyword,note")
        self.assertIn("praise", lines[1])

    def test_label_all_marks_rows_as_auto(self):
        rows = labeller.label_all([{"id": "1", "text": "\u0634\u0643\u0631\u0627"}])
        self.assertEqual(rows[0]["method"], "auto")
        self.assertEqual(rows[0]["label"], "praise")

    def test_review_can_change_a_label(self):
        rows = labeller.label_all([{"id": "1", "text": "\u0634\u0643\u0631\u0627"}])
        answers = iter(["complaint"])
        labeller.review(rows, ask=lambda prompt: next(answers))
        self.assertEqual(rows[0]["label"], "complaint")
        self.assertEqual(rows[0]["method"], "manual")


if __name__ == "__main__":
    unittest.main()
