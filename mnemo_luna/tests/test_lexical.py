import unittest

import numpy as np

from mnemo_luna.lexical import lexical_scores


class LexicalTests(unittest.TestCase):
    def test_topic_outranks_speaker_and_question_words(self):
        rows = ["Alex: what did Alex do", "Bea: coding", "Alex: coffee"]
        scores = lexical_scores(rows, "What did Alex code?")
        self.assertGreater(scores[1], scores[0])
        self.assertGreater(scores[2], 0)

    def test_inflections_keep_extra_weight_on_exact_spelling(self):
        rows = ["books", "book", "booking", "other"]
        scores = lexical_scores(rows, "books")
        self.assertGreater(scores[0], scores[1])
        self.assertGreater(scores[1], 0)
        self.assertEqual(scores[-1], 0)

    def test_numeric_terms_negation_and_non_english_remain_searchable(self):
        rows = ["10", "100", "not", "서울에서", "가요"]
        result = lexical_scores(rows, "서울에서 not 10")
        self.assertEqual(list(np.flatnonzero(result)), [0, 2, 3])

    def test_no_input_or_no_match(self):
        self.assertEqual(lexical_scores([], "Books").shape, (0,))
        np.testing.assert_array_equal(lexical_scores(["Music", "Music"], "Food"), [0., 0.])
