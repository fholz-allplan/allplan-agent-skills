#!/usr/bin/env python3
"""Portable helper regression tests; Python 3.8+, standard library only."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

import allplan_report_tools as tools


class ReportToolTests(unittest.TestCase):
    def validate(self, xml):
        return tools.validate_report(Path("synthetic.rdlc"), ET.fromstring(xml))

    def cli(self, *args):
        run = subprocess.run([sys.executable, str(Path(tools.__file__)), *args],
                             capture_output=True, text=True)
        return run.returncode, json.loads(run.stdout)

    def test_valid_report(self):
        result = self.validate('<Report xmlns="urn:test"><DataProvider>ALLPLAN</DataProvider>'
                               '<Textbox Name="A"/></Report>')
        self.assertTrue(result["static_valid"])
        self.assertEqual(result["warnings"], [])
        self.assertFalse(result["allplan_runtime_tested"])

    def test_duplicate_item_names(self):
        result = self.validate('<Report><Textbox Name="A"/><Textbox Name="A"/></Report>')
        self.assertIn("Duplicate report-item name: A", result["errors"])

    def test_duplicate_datasets_and_fields(self):
        result = self.validate('<Report><DataSet Name="D"><Field Name="X"/>'
                               '<Field Name="X"/></DataSet><DataSet Name="D"/></Report>')
        self.assertEqual(len(result["errors"]), 2)

    def test_missing_dataset_binding(self):
        result = self.validate('<Report><DataSetName>Missing</DataSetName></Report>')
        self.assertEqual(result["errors"], ["Unknown dataset binding: Missing"])

    def test_designer_metadata_is_not_binding(self):
        result = self.validate('<Report xmlns:rd="http://schemas.microsoft.com/SQLServer/'
                               'reporting/reportdesigner"><rd:DataSetName>Metadata'
                               '</rd:DataSetName></Report>')
        self.assertEqual(result["errors"], [])

    def test_legacy_sort_expression(self):
        result = self.validate('<Report><Details><Sorting><SortBy><SortExpression>'
                               '=First(Fields!Diameter.Value)</SortExpression>'
                               '</SortBy></Sorting></Details></Report>')
        self.assertTrue(any(x.startswith("Aggregate detail sort:") for x in result["warnings"]))

    def test_legacy_sort_value(self):
        result = self.validate('<Report><Details><Sorting><SortBy><Value>'
                               '=Sum(Fields!Length.Value)</Value>'
                               '</SortBy></Sorting></Details></Report>')
        self.assertTrue(any(x.startswith("Aggregate detail sort:") for x in result["warnings"]))

    def test_modern_detail_sort(self):
        result = self.validate('<Report><TablixMember><Group Name="Detail"/>'
                               '<SortExpressions><SortExpression><Value>'
                               '=First(Fields!X.Value)</Value></SortExpression>'
                               '</SortExpressions></TablixMember></Report>')
        self.assertTrue(any(x.startswith("Aggregate detail sort:") for x in result["warnings"]))

    def test_group_aggregate_sort_not_mislabeled_as_detail(self):
        result = self.validate('<Report><TablixMember><Group Name="Release"><GroupExpressions>'
                               '<GroupExpression>=Fields!Release.Value</GroupExpression>'
                               '</GroupExpressions></Group><SortExpressions><SortExpression>'
                               '<Value>=First(Fields!X.Value)</Value></SortExpression>'
                               '</SortExpressions></TablixMember></Report>')
        self.assertFalse(any(x.startswith("Aggregate detail sort:") for x in result["warnings"]))

    def test_direct_field_sort(self):
        result = self.validate('<Report><Details><Sorting><SortBy><SortExpression>'
                               '=Fields!Diameter.Value</SortExpression></SortBy>'
                               '</Sorting></Details></Report>')
        self.assertFalse(any(x.startswith("Aggregate detail sort:") for x in result["warnings"]))

    def test_cli_malformed_and_wrong_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.rdlc"
            for content in ("<Report>", "<NotAReport/>"):
                path.write_text(content, encoding="utf-8")
                code, result = self.cli("validate", str(path))
                self.assertEqual(code, 2)
                self.assertIn("error", result)

    def test_cli_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, result = self.cli("inspect", str(Path(tmp) / "missing.rdlc"))
            self.assertEqual(code, 2)
            self.assertIn("error", result)

    def test_cli_attributes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "definitions.xml"
            path.write_text('<AttributeDefinitionCollection><AttributeDefinition>'
                            '<Ifnr>507</Ifnr><Text>Name</Text><Datatype>C</Datatype>'
                            '</AttributeDefinition></AttributeDefinitionCollection>', encoding="utf-8")
            for query in ("507", "@507@", "name"):
                code, result = self.cli("attributes", query, "--file", str(path))
                self.assertEqual(code, 0)
                self.assertEqual(result["matches"][0]["id"], "507")
            code, result = self.cli("attributes", "9999", "--file", str(path))
            self.assertEqual(code, 1)
            self.assertEqual(result["matches"], [])

    def test_cli_paths_and_templates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Fixture Example.RDLC").write_text("<Report/>", encoding="utf-8")
            code, result = self.cli("--xml-root", tmp, "--reports-root", tmp, "paths")
            self.assertEqual(code, 0)
            self.assertTrue(result["xml_root"]["available"])
            code, result = self.cli("--reports-root", tmp, "templates", "--match", "fixture")
            self.assertEqual(code, 0)
            self.assertEqual(result["templates"], ["Fixture Example.RDLC"])


if __name__ == "__main__":
    unittest.main()
