#!/usr/bin/env python3
"""Sync Qt catalogs, including callback contexts and data-driven UI labels."""

import ast
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def dynamic_sources() -> dict[str, set[str]]:
    sources = {
        "MainWindow": {"Query parameter", "Header", "JSON body"},
        "OperationsDialog": {"Info", "Low", "Medium", "High", "Critical", "Any", "All", "Notebook title and body are required"},
        "ExperienceJourneyGraph": {"User", "Device", "Network", "Service edge", "Application"},
        "SettingsDialog": set(),
    }
    presets = json.loads((ROOT / "data/zscaler_operation_presets.json").read_text())
    sources["MainWindow"].update(preset["label"] for preset in presets)
    for node in ast.parse((ROOT / "zscaler_api_client.py").read_text()).body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "AI_PROVIDER_PRESETS" for target in node.targets):
            sources["SettingsDialog"].update(row[0] for row in ast.literal_eval(node.value))
    return sources


def supplement_catalog(path: Path):
    tree = ET.parse(path)
    root = tree.getroot()
    code = path.stem.rsplit("_", 1)[1]
    root.set("language", {"fa": "fa_IR", "pt": "pt_BR", "zh": "zh_CN"}.get(code, code))
    contexts = {context.findtext("name", ""): context for context in root.findall("context")}
    def context(name):
        if name not in contexts:
            contexts[name] = ET.SubElement(root, "context")
            ET.SubElement(contexts[name], "name").text = name
        return contexts[name]
    def add(name, source, original=None):
        target = context(name)
        if any(message.findtext("source") == source for message in target.findall("message")):
            return
        if original is not None:
            target.append(deepcopy(original))
        else:
            message = ET.SubElement(target, "message")
            ET.SubElement(message, "source").text = source
            ET.SubElement(message, "translation", {"type": "unfinished"})
    # lupdate cannot resolve the runtime class of callback receivers.
    remap = {
        "": ("PacWorkspaceDialog",),
        "window": ("MainWindow",),
        "owner": ("MainWindow", "EnvironmentProfilesDialog", "OperationsDialog", "HistoryDialog"),
    }
    for old_name, targets in remap.items():
        old_context = contexts.get(old_name)
        if old_context is not None:
            for message in old_context.findall("message"):
                for target in targets:
                    add(target, message.findtext("source", ""), message)
            root.remove(old_context)
    for name, messages in dynamic_sources().items():
        for source in sorted(messages):
            add(name, source)
    ET.indent(tree, space="    ")
    tree.write(path, encoding="utf-8", xml_declaration=True)


def main():
    catalogs = sorted((ROOT / "translations").glob("zscaler_api_client_*.ts"))
    previous = {path: {(context.findtext("name", ""), message.findtext("source", "")): deepcopy(message.find("translation")) for context in ET.parse(path).findall("context") for message in context.findall("message")} for path in catalogs}
    local_tool = Path(sys.executable).parent / "pyside6-lupdate"
    tool = str(local_tool) if local_tool.is_file() else shutil.which("pyside6-lupdate")
    if not tool:
        raise RuntimeError("Install PySide6 tools to synchronize translation sources")
    subprocess.run([tool, str(ROOT / "zscaler_api_client.py"), str(ROOT / "zscaler_config_services.py"), "-no-obsolete", "-ts", *map(str, catalogs)], check=True)
    for path in catalogs:
        supplement_catalog(path)
        tree = ET.parse(path)
        for context in tree.findall("context"):
            for message in context.findall("message"):
                old = previous[path].get((context.findtext("name", ""), message.findtext("source", "")))
                translation = message.find("translation")
                if old is not None and old.text and old.get("type") not in {"unfinished", "vanished", "obsolete"} and translation is not None and translation.get("type") == "unfinished":
                    message.remove(translation)
                    message.append(deepcopy(old))
        ET.indent(tree, space="    ")
        tree.write(path, encoding="utf-8", xml_declaration=True)
    print(f"Synchronized {len(catalogs)} catalogs, including dynamic labels and callback contexts")


if __name__ == "__main__":
    main()
