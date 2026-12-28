"""Local regression tests for evidence links, independent of working releases."""
import base64
import gzip
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import review_matches as links


class ReviewMatches(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dist = Path(directory.name)

    def write(self, project, data):
        path = links.page(project, self.dist)
        path.parent.mkdir(exist_ok=True, parents=True)
        content = json.dumps(data)
        name = "data"
        if project in ("avilist", "mammals"):
            name = "payload"
            content = base64.b64encode(gzip.compress(content.encode())).decode()
        path.write_text(f'<script id="{name}">{content}</script>', encoding="utf8")

    def lookup(self, project):
        js = links.component(project, dist=self.dist)
        self.assertEqual(links.declaration("<script>\n" + js + "\n</script>"), js)
        return json.loads(js[len(links.PREFIX):-1])

    def test_herps_identity_and_evidence(self):
        tax, lit = "herps_taxonomy", "herps_literature"
        self.assertEqual(self.lookup(tax)["matches"], [])
        self.write(tax, {"keys":["cat","gbif"], "rows":[["P001 A","1"],["P001 A","2"]]})
        work = {"ix":[["1","P001 A"],["2","P001 A"],["3","P1 A"],["4","P001 A"]],
                "papers":[{"evidence":[{"record":"2","cat":"P001 A"}]}]}
        self.write(lit, work)
        self.assertEqual(self.lookup(lit)["index"], "1100")
        self.assertEqual(self.lookup(tax)["matches"], ["2/P001 A"])
        self.assertEqual(self.lookup(lit)["path"], "research/herps/taxonomy/")
        work["papers"][0]["evidence"][0]["cat"] = "P1 A"
        self.write(lit, work)
        with self.assertRaises(ValueError):
            self.lookup(tax)

    def test_bird_prefixes_and_evidence(self):
        self.write("avilist", {"rows": [["S37"], ["E37"], ["A37"]]})
        data = {"links": [{"catalog": "S37"}] * 2, "birds": {"S37": {}, "B37": {}},
                "fields": ["name", "catalog"], "ix": [["same", "E37"], ["same", "E38"]]}
        self.write("birds", data)
        self.assertEqual(self.lookup("avilist")["path"], "research/literature/")
        self.assertEqual(self.lookup("birds")["path"], "research/avilist/")
        self.assertEqual(self.lookup("avilist")["matches"], ["S37"])
        self.assertEqual(self.lookup("birds")["index"], "10")
        self.assertEqual(self.lookup("birds")["matches"], ["S37"])
        data["links"].append({"catalog": "E37"})
        self.write("birds", data)
        self.assertEqual(self.lookup("avilist")["matches"], ["E37", "S37"])

    def test_qualified_fossils_and_outside_numbers(self):
        self.write("mammals", {"keys": ["cat", "sid"],
                                "rows": [["1159", "CMVP-1"], ["1159", "CMVP-2"], ["136A", "CMVP-3"]]})
        self.write("paleo", {"papers": [{"evidence": [{"record": "1"}, {"record": "X"}]}],
                             "ix": [["1", "01159"], ["2", "1159"], ["3", "136 A"], ["4", "1159"]],
                             "outside": {"X": ["Outside", "1159"]}})
        self.assertEqual(self.lookup("mammals")["matches"], ["1/1159"])
        self.assertEqual(self.lookup("paleo")["index"], "1110")

    def test_unknown_occurrence_stops_build(self):
        self.write("paleo", {"papers": [{"evidence": [{"record": "10"}]}],
                             "ix": [], "outside": {}})
        with self.assertRaisesRegex(ValueError, "Unknown occurrence"):
            self.lookup("mammals")

    def test_archived_source_uses_its_frozen_input(self):
        js = links.PREFIX + '{"matches":[]};'
        (self.dist / "birds-partner.js").write_text(js + "\n", encoding="utf8")
        with patch.object(links, "HERE", self.dist):
            self.assertEqual(links.embedded("birds"), js)


if __name__ == "__main__":
    unittest.main()
