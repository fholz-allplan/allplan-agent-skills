#!/usr/bin/env python3
"""Read-only Allplan report inspection and static checks; Python 3.8+."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

SKILL_ROOT = Path(__file__).resolve().parents[1]
ITEMS = {"Textbox", "Table", "Tablix", "Matrix", "List", "Rectangle",
         "Image", "Line", "Chart", "Subreport", "CustomReportItem", "GaugePanel", "Map"}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def children(node, name):
    return [e for e in node if local(e.tag) == name]


def descendants(node, name):
    return [e for e in node.iter() if local(e.tag) == name]


def child_text(node, name):
    found = children(node, name)
    return (found[0].text or "").strip() if found else ""


def path_checked(value, directory=False):
    if os.name != "nt" and re.match(r"^[A-Za-z]:[\\/]", str(value)):
        raise ValueError("Windows path is not accessible on this host. Run on Windows "
                         "or provide an explicit mounted/uploaded path: " + str(value))
    path = Path(value).expanduser()
    if not (path.is_dir() if directory else path.is_file()):
        raise ValueError(("Directory" if directory else "File") + " not found: " + str(path))
    return path


def parse_report(value):
    path = path_checked(value)
    root = ET.parse(path).getroot()
    if local(root.tag) != "Report":
        raise ValueError("Expected a Report root element: " + str(path))
    return path, root


def inspect_report(path, root):
    datasets = []
    for ds in children(next(iter(children(root, "DataSets")), ET.Element("empty")), "DataSet"):
        fields = []
        for field in descendants(ds, "Field"):
            fields.append({"name": field.get("Name"), "data_field": child_text(field, "DataField"),
                           "value": child_text(field, "Value"),
                           "type": child_text(field, "TypeName")})
        datasets.append({"name": ds.get("Name"), "fields": fields,
                         "commands": [(e.text or "").strip() for e in descendants(ds, "CommandText")]})
    page_tags = {"PageWidth", "PageHeight", "LeftMargin", "RightMargin", "TopMargin", "BottomMargin"}
    return {
        "file": str(path),
        "namespace": root.tag[1:].split("}")[0] if root.tag.startswith("{") else "",
        "providers": [(e.text or "").strip() for e in descendants(root, "DataProvider")],
        "datasets": datasets,
        "parameters": [{"name": p.get("Name"), "type": child_text(p, "DataType"),
                        "prompt": child_text(p, "Prompt")} for p in descendants(root, "ReportParameter")],
        "layout_counts": dict(Counter(local(e.tag) for e in root.iter() if local(e.tag) in ITEMS)),
        "page": {local(e.tag): e.text for e in root.iter() if local(e.tag) in page_tags},
        "subreports": [child_text(e, "ReportName") for e in descendants(root, "Subreport")],
        "code_modules": [(e.text or "").strip() for e in descendants(root, "CodeModule")],
        "embedded_images": [e.get("Name") for e in descendants(root, "EmbeddedImage")],
        "has_embedded_code": bool(descendants(root, "Code")),
    }


def validate_report(path, root):
    errors, warnings = [], []
    item_names = [e.get("Name") for e in root.iter() if local(e.tag) in ITEMS and e.get("Name")]
    errors.extend("Duplicate report-item name: " + n for n, c in Counter(item_names).items() if c > 1)
    datasets = descendants(root, "DataSet")
    ds_names = [e.get("Name") for e in datasets if e.get("Name")]
    errors.extend("Duplicate dataset name: " + n for n, c in Counter(ds_names).items() if c > 1)
    for ds in datasets:
        field_names = [e.get("Name") for e in descendants(ds, "Field") if e.get("Name")]
        errors.extend("Duplicate field in {}: {}".format(ds.get("Name"), n)
                      for n, c in Counter(field_names).items() if c > 1)
    for e in descendants(root, "DataSetName"):
        # Designer metadata has its own namespace and is not a binding.
        if e.tag.startswith("{") and "reportdesigner" in e.tag.split("}")[0].lower():
            continue
        if (e.text or "").strip() not in ds_names:
            errors.append("Unknown dataset binding: " + (e.text or ""))
    sort_blocks = []
    for detail in descendants(root, "Details"):
        sort_blocks.extend(descendants(detail, "Sorting"))
        sort_blocks.extend(descendants(detail, "SortExpressions"))
    for member in descendants(root, "TablixMember"):
        groups = children(member, "Group")
        if groups and not any(descendants(group, "GroupExpression") for group in groups):
            sort_blocks.extend(children(member, "SortExpressions"))
    for sorting in sort_blocks:
        for e in sorting.iter():
            if local(e.tag) in {"Value", "SortExpression"}:
                if re.search(r"\b(First|Last|Sum|Avg|Count|Min|Max)\s*\(", e.text or "", re.I):
                    warnings.append("Aggregate detail sort: " + (e.text or ""))
    providers = [(e.text or "").strip() for e in descendants(root, "DataProvider")]
    if not providers:
        warnings.append("No DataProvider found; confirm Allplan data integration.")
    for provider in providers:
        if provider.upper() != "ALLPLAN":
            warnings.append("Non-ALLPLAN provider: " + provider)
    if not root.tag.startswith("{"):
        warnings.append("No report-definition namespace.")
    return {"file": str(path), "static_valid": not errors, "errors": errors,
            "warnings": warnings, "allplan_runtime_tested": False,
            "limits": "Not XSD validation, expression evaluation, quantity validation, or rendering."}


def attributes(args):
    warnings = []
    if args.file:
        files = [path_checked(p) for p in args.file]
    else:
        root = path_checked(args.xml_root, directory=True)
        config = json.loads((SKILL_ROOT / "assets/allplan-paths.json").read_text(encoding="utf-8"))
        preferred = [root / name for name in config["preferred_attribute_files"]]
        files = [p for p in preferred if p.is_file()]
        warnings = ["Preferred definition file missing: " + str(p) for p in preferred if not p.is_file()]
        if not files:
            files = sorted(root.rglob("AttributeDefinitionCollection*.xml"))
        if not files:
            raise ValueError("No attribute-definition XML found; use --file with an explicit path.")
    query = args.query.strip().strip("@")
    records = []
    for file in files:
        root = ET.parse(file).getroot()
        for element in descendants(root, "AttributeDefinition"):
            number, label = child_text(element, "Ifnr"), child_text(element, "Text")
            match = number == query if query.isdigit() else query.casefold() in label.casefold()
            if match:
                records.append({"file": str(file), "id": number, "label": label,
                                "datatype": child_text(element, "Datatype"),
                                "definition_xml": ET.tostring(element, encoding="unicode")})
    return {"matches": records, "warnings": warnings}, 0 if records else 1


def main():
    config = json.loads((SKILL_ROOT / "assets/allplan-paths.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml-root", default=config["xml_root"])
    parser.add_argument("--reports-root", default=config["reports_root"])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("paths")
    attr = sub.add_parser("attributes")
    attr.add_argument("query")
    attr.add_argument("--file", action="append")
    templates = sub.add_parser("templates")
    templates.add_argument("--match", default="")
    for name in ("inspect", "validate"):
        sub.add_parser(name).add_argument("file")
    args = parser.parse_args()
    status = 0
    try:
        if args.command == "paths":
            result = {}
            for name, value in (("xml_root", args.xml_root), ("reports_root", args.reports_root)):
                try:
                    path_checked(value, directory=True)
                    result[name] = {"path": value, "available": True}
                except ValueError as exc:
                    result[name] = {"path": value, "available": False, "reason": str(exc)}
                    status = 1
        elif args.command == "attributes":
            result, status = attributes(args)
        elif args.command == "templates":
            root = path_checked(args.reports_root, directory=True)
            files = sorted(str(p.relative_to(root)) for p in root.rglob("*")
                           if p.is_file() and p.suffix.lower() in {".rdl", ".rdlc"}
                           and args.match.casefold() in str(p.relative_to(root)).casefold())
            result, status = {"root": str(root), "templates": files}, 0 if files else 1
        else:
            path, root = parse_report(args.file)
            if args.command == "inspect":
                result = inspect_report(path, root)
            else:
                result = validate_report(path, root)
                status = 0 if result["static_valid"] else 1
    except (OSError, ET.ParseError, ValueError) as exc:
        result, status = {"error": str(exc)}, 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return status


if __name__ == "__main__":
    sys.exit(main())
