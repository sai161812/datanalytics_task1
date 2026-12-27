from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

import pandas as pd

SCRIPT = Path(__file__).resolve().parents[1] / "main.py"


class SizeParsingTests(unittest.TestCase):
    def test_invalid_sizes_are_skipped_without_losing_valid_apps(self):
        invalid = ["unknownM", "badk", "M", "infM", "-1k", "Varies with device", None]
        data = pd.DataFrame({
            "Category": "TOOLS",
            "Installs": "1,000+",
            "Size": invalid + ["10M", "10240k", "9.5M"],
            "Rating": 4.5,
            "Last Updated": "January 1, 2020",
            "Reviews": [100] * len(invalid) + [20, 30, 40],
        })
        with patch("pandas.read_csv", return_value=data), patch("plotly.graph_objects.Figure.write_html"):
            result = runpy.run_path(str(SCRIPT))

        self.assertTrue(result["data"]["Size_MB"].iloc[:len(invalid)].isna().all())
        self.assertEqual(result["qualified_apps"]["Size_MB"].tolist(), [10.0, 10.0])
        self.assertEqual(result["summary"]["Review_Count"].tolist(), [50])
