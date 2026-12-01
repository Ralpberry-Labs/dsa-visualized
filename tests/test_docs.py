"""Checks on the generated Markdown: up to date, and Mermaid kept simple."""

import glob
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_FILES = [os.path.join(ROOT, "README.md")] + sorted(glob.glob(os.path.join(ROOT, "topics", "*.md")))
BLOCK = re.compile(r"```mermaid\n(.*?)```", re.S)
RESERVED_IDS = {"end", "graph", "subgraph", "style", "class", "click"}


class TestDocs(unittest.TestCase):
    def test_generated_files_are_fresh(self):
        result = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py"), "--check"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_no_orphan_topic_pages(self):
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import build
        expected = {os.path.basename(t["file"]) for t in build.TOPICS}
        self.assertEqual(set(os.listdir(os.path.join(ROOT, "topics"))), expected)

    def test_every_topic_page_has_all_sections(self):
        pages = MD_FILES[1:]
        self.assertGreaterEqual(len(pages), 20)
        for path in pages:
            with open(path, encoding="utf-8") as f:
                text = f.read()
            for section in ["## Diagram", "## Step-by-step trace", "## Complexity", "```python", "```mermaid"]:
                self.assertIn(section, text, f"{section} missing in {path}")

    def test_mermaid_blocks_are_simple(self):
        count = 0
        for path in MD_FILES:
            with open(path, encoding="utf-8") as f:
                blocks = BLOCK.findall(f.read())
            for block in blocks:
                count += 1
                lines = block.strip().splitlines()
                self.assertRegex(lines[0], r"^(flowchart|graph) (LR|RL|TD|TB|BT)$", path)
                depth = 0
                for line in lines[1:]:
                    s = line.strip()
                    if s.startswith("subgraph "):
                        depth += 1
                        continue
                    if s == "end":
                        depth -= 1
                        self.assertGreaterEqual(depth, 0, path)
                        continue
                    self.assertEqual(s.count('"') % 2, 0, f"unbalanced quotes in {path}: {s}")
                    unquoted = re.sub(r'"[^"]*"', '""', s)
                    for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", unquoted):
                        self.assertNotIn(token, RESERVED_IDS, f"reserved id in {path}: {s}")
                    quoted = re.findall(r'"([^"]*)"', s)
                    for label in quoted:
                        self.assertNotRegex(label, r"[<>]", f"angle bracket in label in {path}: {s}")
                self.assertEqual(depth, 0, f"unclosed subgraph in {path}")
        self.assertGreater(count, 40)


if __name__ == "__main__":
    unittest.main()
