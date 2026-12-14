import unittest

from bot import format_section


class FormatSectionTests(unittest.TestCase):
    def test_formats_pairs_and_unpacks_unexpected_item_shapes(self):
        rendered = format_section(
            "Тарифы",
            [
                ("Полный уют", "Скидка 20%"),
                ("Пять ночей по цене четырёх",),
                "Раннее бронирование",
                ("Семейный тариф", "Завтрак включён", "Дети бесплатно"),
                (),
            ],
            "📰",
        )

        self.assertIn("<b>Полный уют</b>", rendered)
        self.assertIn("Скидка 20%", rendered)
        self.assertIn("<b>Пять ночей по цене четырёх</b>", rendered)
        self.assertIn("<b>Раннее бронирование</b>", rendered)
        self.assertIn("Завтрак включён Дети бесплатно", rendered)


if __name__ == "__main__":
    unittest.main()
