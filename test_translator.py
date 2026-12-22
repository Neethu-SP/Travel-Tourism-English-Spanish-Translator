
"""Regression tests for the English-to-Spanish travel translator.

Run from this folder with: python -m unittest -v
Only Python's standard library is required.
"""

import unittest
from pathlib import Path
from translator import TravelTranslator


PROJECT_DIR = Path(__file__).resolve().parent


class TravelTranslatorTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.translator = TravelTranslator(
            PROJECT_DIR / "travel_dataset.csv"
        )

    def test_all_dataset_examples_translate_correctly(self):
        """Every stored English example must return its stored Spanish answer."""
        self.assertTrue(self.translator.data)

        for row in self.translator.data:
            with self.subTest(english=row["english"]):
                self.assertEqual(
                    self.translator.translate(row["english"]),
                    row["spanish"],
                )

    def test_dataset_count_is_expected(self):
        """Update this number whenever the dataset intentionally changes."""
        self.assertEqual(len(self.translator.data), 145)

    def test_case_punctuation_and_extra_spaces(self):
        self.assertEqual(
            self.translator.translate("  WHERE IS THE AIRPORT!!!  "),
            "¿Dónde está el aeropuerto?",
        )

    def test_find_place_variation(self):
        self.assertEqual(
            self.translator.translate(
                "Where can I find the pharmacy?"
            ),
            "¿Dónde puedo encontrar la farmacia?",
        )

    def test_directions_with_masculine_place(self):
        self.assertEqual(
            self.translator.translate(
                "How do I get to the museum?"
            ),
            "¿Cómo puedo llegar al museo?",
        )

    def test_directions_with_feminine_place(self):
        self.assertEqual(
            self.translator.translate(
                "How can I get to the pharmacy?"
            ),
            "¿Cómo puedo llegar a la farmacia?",
        )

    def test_need_to_go_to_airport_without_the(self):
        self.assertEqual(
            self.translator.translate(
                "I need to go to airport"
            ),
            "Necesito ir al aeropuerto.",
        )
    def test_future_travel(self):
        self.assertEqual(
            self.translator.translate("I will visit the museum tomorrow."),
            "Mañana visitaré el museo."
        )

    def test_future_travel_to_paris(self):
        self.assertEqual(
            self.translator.translate("I will travel to Paris tomorrow."),
            "Mañana viajaré a París."
        )

    def test_doctor_request(self):
        self.assertEqual(
            self.translator.translate("I need a doctor."),
            "Necesito un médico."
        )

    def test_menu_request(self):
        self.assertEqual(
            self.translator.translate("Can I see the menu?"),
            "¿Puedo ver el menú?"
        )   
    def test_need_to_go_to_feminine_place(self):
        self.assertEqual(
            self.translator.translate(
                "I need to go to the pharmacy"
            ),
            "Necesito ir a la farmacia.",
        )

    def test_unknown_go_to_place_is_not_guessed(self):
        self.assertIsNone(
            self.translator.translate(
                "I need to go to Atlantis"
            )
        )

    def test_one_night_singular(self):
        self.assertEqual(
            self.translator.translate(
                "I need a room for 1 night."
            ),
            "Necesito una habitación para una noche.",
        )

    def test_multiple_nights(self):
        self.assertEqual(
            self.translator.translate(
                "I would like a room for 3 nights"
            ),
            "Necesito una habitación para tres noches.",
        )

    def test_ticket_destination_variation(self):
        self.assertEqual(
            self.translator.translate(
                "I need a ticket to Paris."
            ),
            "Necesito un billete a París.",
        )

    def test_ticket_request_does_not_raise_error(self):
        """Ticket requests must translate without a KeyError."""
        result = self.translator.translate(
            "I need a ticket to Paris."
        )
        self.assertEqual(
            result,
            "Necesito un billete a París.",
        )

    def test_unknown_place_is_not_guessed(self):
        self.assertIsNone(
            self.translator.translate(
                "Where is the moon base?"
            )
        )

    def test_unknown_destination_is_not_guessed(self):
        self.assertIsNone(
            self.translator.translate(
                "I need a ticket to Atlantis."
            )
        )

    def test_unsupported_sentence_is_not_guessed(self):
        self.assertIsNone(
            self.translator.translate(
                "I would like to rent a car tomorrow."
            )
        )

    def test_empty_and_whitespace_input(self):
        self.assertIsNone(self.translator.translate(""))
        self.assertIsNone(
            self.translator.translate("   \t  ")
        )

    def test_non_string_input(self):
        self.assertIsNone(self.translator.translate(None))
        self.assertIsNone(self.translator.translate(123))

    def test_dataset_has_required_columns_and_no_blank_translations(self):
        self.assertTrue(self.translator.data)

        for row in self.translator.data:
            with self.subTest(english=row["english"]):
                self.assertTrue(row["category"].strip())
                self.assertTrue(row["english"].strip())
                self.assertTrue(row["spanish"].strip())


if __name__ == "__main__":
    unittest.main(verbosity=2)
