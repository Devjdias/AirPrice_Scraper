# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline fare-extraction regressions; no Chrome or network is used."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from scrapers_utils import _extract_price, _normalize_price_text, extract_lowest_price
from latam_scraper import _extract_lowest_price_from_text


class TextElement:
    def __init__(self, text):
        self.text = text


class FlightCard:
    def __init__(self, text="", price_parts=()):
        self.text = text
        self.parts = [TextElement(part) for part in price_parts]

    def find_elements(self, by, selector):
        return self.parts


class PriceExtractionTests(unittest.TestCase):
    def test_normalizes_supported_price_formats(self):
        for text, expected in [
            ("R$ 1.234,56", 1234.56), ("1234.56", 1234.56),
            ("1.234", 1234.0), ("BRL\u00a01.234,56", 1234.56),
            ("R$ 1.234,\n56", 1234.56), ("R$ 80,00", 80.0),
        ]:
            with self.subTest(text=text):
                self.assertEqual(_normalize_price_text(text), expected)
        self.assertIsNone(_normalize_price_text("unavailable"))
        self.assertIsNone(_normalize_price_text(""))

    def test_currency_wrapper_wins_over_integer_and_cent_spans(self):
        card = FlightCard(price_parts=["R$ 1.234,56", "1.234", "56", ",56"])
        self.assertEqual(_extract_price(card, "price"), 1234.56)

    def test_decimal_wrapper_wins_without_currency_symbol(self):
        card = FlightCard(price_parts=["1.234,56", "1.234", "56", ",56"])
        self.assertEqual(_extract_price(card, "price"), 1234.56)

    def test_rejects_duration_times_and_cent_fragments(self):
        card = FlightCard(price_parts=["2 h 15 min", "12:30", ",56", "0,00"])
        self.assertIsNone(_extract_price(card, "price"))

    def test_lowest_fare_keeps_correct_card_and_first_tie(self):
        cards = [FlightCard(price_parts=[text]) for text in
                 ["R$ 1.234,56", "R$ 929,45", "R$ 929,45"]]
        self.assertEqual(extract_lowest_price(cards, "price"),
                         {"price": 929.45, "card_index": 1, "total_prices": 3})

    def test_text_fallback_preserves_cents_and_counts_each_amount_once(self):
        cards = [FlightCard("Saida 12:30 Chegada 14:50 R$ 1.234,56"),
                 FlightCard("Preço a partir de R$ 929,45")]
        self.assertEqual(_extract_lowest_price_from_text(cards),
                         {"price": 929.45, "card_index": 1, "total_prices": 2})

    def test_text_fallback_handles_integer_fares_and_threshold(self):
        cards = [FlightCard("BRL 1.234"), FlightCard("Preço a partir de 880"),
                 FlightCard("R$ 79,99"), FlightCard("2 h 15 min 12:30 14:50")]
        self.assertEqual(_extract_lowest_price_from_text(cards),
                         {"price": 880.0, "card_index": 1, "total_prices": 2})

    def test_text_fallback_does_not_accept_a_partial_malformed_decimal(self):
        self.assertEqual(_extract_lowest_price_from_text([FlightCard("R$ 1.234,567")]), {})


if __name__ == "__main__":
    unittest.main()
