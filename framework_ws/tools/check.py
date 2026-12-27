"""Offline cross-checks for the recipes, source interfaces and local links."""

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(__file__).resolve().parents[1]
src = root / "src"
interfaces = src / "fw_interfaces"
types = (interfaces / "TYPES.md").read_text()
graph = (root / "docs/GRAPH.md").read_text()
cmake = (interfaces / "CMakeLists.txt").read_text()
problems = []
docs = [root / "README.md", *root.glob("docs/*.md"), *src.glob("*/*.md")]
packages = sorted(src.glob("*/package.xml"))
definitions = sorted(p for p in interfaces.glob("*/*") if p.suffix in {".msg", ".srv", ".action"})


def check(valid, note):
    if not valid:
        problems.append(str(note))


for manifest in packages:
    directory = manifest.parent
    cookbook = directory / "COOKBOOK.md"
    check(ET.parse(manifest).findtext("name") == directory.name, manifest)
    check(cookbook.is_file() and cookbook.stat().st_size > 500, cookbook)
    check((directory / "CMakeLists.txt").is_file(), directory)
    check(f"src/{directory.name}/COOKBOOK.md" in (root / "README.md").read_text(), directory)

for path in docs:
    body = path.read_text()
    check(body.count("```") % 2 == 0, path)
    for link in re.findall(r'\]\(([^)]+)\)', body):
        if not link.startswith(("https://", "http://", "#")):
            check((path.parent / link.split("#")[0]).is_file(), f"{path}: {link}")

all_recipes = "\n".join(p.read_text() for p in src.glob("*/COOKBOOK.md"))
for spec in definitions:
    rel = spec.relative_to(interfaces).as_posix()
    check(f'"{rel}"' in cmake, f"{rel} missing in CMake")
    section = types.partition(f"## [{rel}]({rel})")[2].split("\n## ")[0]
    check(f"```text\n{spec.read_text()}```" in section, f"schema drift: {rel}")
    check(re.search(rf"\b{spec.stem}\b", all_recipes), f"undocumented: {rel}")
    if spec.suffix != ".msg":
        check(f"| {spec.stem} |" in graph, f"missing endpoint: {rel}")
    if "--bindings" in sys.argv:
        from importlib import import_module

        from rclpy.serialization import deserialize_message, serialize_message
        cls = getattr(import_module(f"fw_interfaces.{spec.parent.name}"), spec.stem)
        parts = {".msg": [cls], ".srv": [], ".action": []}[spec.suffix]
        if spec.suffix == ".srv":
            parts = [cls.Request, cls.Response]
        elif spec.suffix == ".action":
            parts = [cls.Goal, cls.Result, cls.Feedback]
        for part in parts:
            instance = part()
            check(deserialize_message(serialize_message(instance), part) == instance, part)

if problems:
    sys.exit("\n".join(problems))
print(f"{len(packages)} packages, {len(definitions)} interfaces, {len(docs)} Markdown files checked")
