from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

SCRIPT = Path(__file__).resolve().parents[1] / "main.py"


class ReviewAggregationTests(unittest.TestCase):
    def test_string_review_counts_are_added_numerically(self):
        data = pd.DataFrame({
            "Category": ["TOOLS", "TOOLS"],
            "Installs": ["1,000+", "2,000+"],
            "Size": ["20M", "30M"],
            "Rating": [4.5, 4.0],
            "Last Updated": ["January 1, 2020", "January 2, 2020"],
            "Reviews": ["100", "200"],
        })
        # Avoid writing a chart or opening a browser, regardless of local time.
        with patch("pandas.read_csv", return_value=data), patch("plotly.graph_objects.Figure.write_html"):
            result = runpy.run_path(str(SCRIPT))
        self.assertEqual(result["summary"]["Review_Count"].tolist(), [300])
        self.assertEqual(result["summary"]["Average_Rating"].tolist(), [4.25])
        self.assertEqual(list(result["chart"].data[1].y), [300])

    def test_chart_keeps_top_ten_categories_in_total_install_order(self):
        # Each TOOLS app trails BOOKS, but together they rank first.
        data = pd.DataFrame({
            "Category": ["BOOKS", "TOOLS", "TOOLS", "ART"] + list("CDEFGHIJ"),
            "Installs": ["9,000+", "5,000+", "6,000+", "1+"] + list(range(2, 10)),
            "Size": "20M",
            "Rating": [4.2, 4.0, 5.0, 4.1] + [4.0] * 8,
            "Last Updated": "January 1, 2020",
            "Reviews": [500, 10, 20, 50] + [1] * 8,
        })
        with patch("pandas.read_csv", return_value=data), patch("plotly.graph_objects.Figure.write_html"):
            result = runpy.run_path(str(SCRIPT))

        ratings, reviews = result["chart"].data
        expected = ["TOOLS", "BOOKS"] + list("JIHGFEDC")
        self.assertEqual(list(ratings.x), expected)
        self.assertEqual(list(reviews.x), expected)
        self.assertEqual(list(ratings.y[:2]), [4.5, 4.2])
        self.assertEqual(list(reviews.y[:2]), [30, 500])

    def test_large_review_counts_do_not_flatten_ratings(self):
        data = pd.DataFrame({
            "Category": ["TOOLS", "BOOKS"],
            "Installs": ["10,000,000+", "1,000,000+"],
            "Size": "20M",
            "Rating": [4.5, 4.0],
            "Last Updated": "January 1, 2020",
            "Reviews": [3_000_000, 500],
        })
        with patch("pandas.read_csv", return_value=data), patch("plotly.graph_objects.Figure.write_html"):
            chart = runpy.run_path(str(SCRIPT))["chart"]

        ratings, reviews = chart.data
        self.assertEqual(list(ratings.y), [4.5, 4.0])
        self.assertEqual(list(reviews.y), [3_000_000, 500])
        self.assertEqual(reviews.yaxis, "y2")
        self.assertEqual(ratings.yaxis, "y")
        self.assertEqual(chart.layout.yaxis.range, (0, 5))
        self.assertEqual(chart.layout.yaxis2.overlaying, "y")
        self.assertEqual(chart.layout.yaxis2.side, "right")
        self.assertNotEqual(ratings.offsetgroup, reviews.offsetgroup)
