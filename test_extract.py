import unittest
from unittest.mock import patch

from extract import ask
from schema import Extracted


class TestExtraction(unittest.TestCase):

    @patch("extract.call_model")
    def test_valid_first_attempt(self, mock_model):

        mock_model.return_value = (
            '{"job_title": "Python Developer",'
            '"skills": ["Python"]}'
        )

        result = ask(
            None,
            "mock-model",
            "Extract a job advertisement",
            Extracted
        )

        self.assertEqual(
            result.job_title,
            "Python Developer"
        )

        self.assertEqual(mock_model.call_count, 1)


    @patch("extract.call_model")
    def test_retry_with_validation_error(self, mock_model):

        mock_model.side_effect = [
            '{"skills": "Python"}',
            '{"skills": ["Python"]}'
        ]

        result = ask(
            None,
            "mock-model",
            "Extract job details",
            Extracted
        )

        self.assertEqual(result.skills, ["Python"])

        self.assertEqual(mock_model.call_count, 2)

        second_prompt = mock_model.call_args_list[1].args[2]

        self.assertIn("Validation error", second_prompt)

        self.assertIn("skills", second_prompt)


    @patch("extract.call_model")
    def test_maximum_three_attempts(self, mock_model):

        mock_model.return_value = '{"skills": "Python"}'

        with self.assertRaises(RuntimeError):

            ask(
                None,
                "mock-model",
                "Extract job details",
                Extracted
            )

        self.assertEqual(mock_model.call_count, 3)


if __name__ == "__main__":
    unittest.main()
