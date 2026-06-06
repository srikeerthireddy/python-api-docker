import sys
import unittest

sys.path.insert(0, '.')

from sentiment import _adjust_label_and_score, _is_sarcastic


class SentimentSarcasmTests(unittest.TestCase):
    def test_detects_sarcasm_in_quoted_positive_praise(self):
        self.assertTrue(_is_sarcastic('Yeah right, this release is "perfect".'))

    def test_reverses_label_for_sarcastic_positive_praise(self):
        result = _adjust_label_and_score(
            'Yeah right, this release is "perfect".',
            {
                'label': 'positive',
                'positive': 0.95,
                'neutral': 0.03,
                'negative': 0.02,
            },
        )

        self.assertEqual(result['label'], 'negative')
        self.assertLess(result['sentiment_score'], 0)


if __name__ == '__main__':
    unittest.main()
