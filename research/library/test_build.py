"""在本目录运行 python -B -m unittest -v。测试不联网。"""
import json
import tempfile
import unittest
from pathlib import Path

try:
    from . import build
except ImportError:
    import build


class CatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build.compile_catalog()
        cls.records = {r["id"]: r for r in cls.data["records"]}
        cls.items = {i["key"]: i for i in cls.data["items"]}
        cls.sections = {s["id"]: s for s in cls.data["sections"]}

    def test_shelf_matches_reading_notes(self):
        shelf = build.reading_pages.annotated_shelf()
        self.assertEqual(len(shelf), 18)
        self.assertEqual([b["no"] for b in shelf if b["group"]], ["01", "06", "11", "15"])
        self.assertEqual([b["id"] for b in shelf[10:]], [f"L{i}" for i in range(606, 614)])
        for b in shelf:
            self.assertTrue(b["note"] and b["items"])
            self.assertIn(b["id"], self.records)
            self.assertTrue(set(b["items"]) <= self.items.keys())

    def test_crosswalk(self):
        for n in range(1, 104):
            code = f"L{n:02}"
            expected = f"S{n:02}" if n <= 30 else f"S{n - 42:02}" if n >= 73 else ""
            self.assertEqual(self.records[code]["source"], expected)
        self.assertEqual(self.items["C51"]["s"], "13.3")
        self.assertEqual(self.items["C51"]["typ"], "核心概念")
        self.assertEqual(self.items["C43"]["s"], "7.2")
        self.assertEqual(self.items["C43"]["typ"], "联读词")
        self.assertIn("C39", self.items["C43"]["seeAlso"])

    def test_capacity(self):
        cap = self.items["C60"]
        self.assertEqual((cap["name"], cap["level"], cap["s"]), ("能力建设", "统领", "12.3"))
        self.assertEqual(sum(i["typ"] == "核心概念" and i["level"] == "统领" for i in self.items.values()), 7)
        self.assertTrue({"L323", "L324", "L502", "L503"} <= set(cap["additionalEvidence"]))
        for n, code in enumerate(["L501","L324","L502","L323","L503","L504"], 62):
            self.assertEqual(self.records[code]["source"], f"S{n}")
            self.assertIn("C60", self.records[code]["related"])

    def test_links(self):
        pairs = {(a["item"], a["id"]): a for a in self.data["links"]}
        self.assertEqual(len(pairs), len(self.data["links"]))
        self.assertEqual(set(pairs), {(key, r["id"]) for r in self.records.values() for key in r["related"]})
        for key, i in self.items.items():
            self.assertIn(key, self.sections[i["s"]]["groups"] + self.sections[i["s"]]["extended"])
            ids = set(i["additionalEvidence"] + i["additionalResearch"])
            for group in ("classic", "direct"):
                self.assertGreaterEqual(len(i[group]), 5)
                for pos, ref in enumerate(i[group], 1):
                    ids.add(ref["id"])
                    pair = pairs[key, ref["id"]]
                    self.assertEqual((pair[group + "Order"], pair[group + "Role"]), (pos, ref["role"]))
            self.assertEqual(ids, {code for k, code in pairs if k == key})
            self.assertEqual(len(ids), i["totalDistinct"])
            for code in ids:
                self.assertIn(i["s"], self.records[code]["sections"])

    def test_section_index(self):
        for sid, sec in self.sections.items():
            self.assertTrue(sec["question"].strip())
            expected = set(sec["primary"] + sec["priorityNew"] + sec["additionalPrimary"] + sec["additionalResearch"])
            expected.update(a["id"] for a in self.data["links"] if a["section"] == sid)
            for p in self.data["policies"]:
                self.assertEqual(p["id"], self.records[p["id"]]["id"])
                self.assertEqual(p["key"], self.records[p["id"]]["pcode"])
                self.assertEqual(sid in p["sections"], p["key"] in sec["policy"] + sec["additionalPolicy"])
                if sid in p["sections"]:
                    expected.add(p["id"])
            self.assertEqual(expected, {r["id"] for r in self.records.values() if sid in r["sections"]})
            self.assertEqual(set(sec["priorityNew"]), {r["id"] for r in self.records.values() if sid in r["priorityFor"]})

    def test_static_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "public"
            build.build(out)
            js = (out / "data.js").read_text(encoding="utf-8")
            self.assertTrue(js.startswith("window.CATALOG=") and js.endswith(";\n"))
            payload = json.loads(js[len("window.CATALOG="):-2])
            ids = payload.pop("readingIds")
            self.assertEqual(self.data, payload)
            self.assertEqual(len(set(ids)), 83)
            self.assertEqual(set(ids), {x["key"] for x in payload["items"]
                                        if x["typ"] in {"核心概念", "重点学理", "综合应用"}})
            self.assertEqual(len(list((out / "reading").glob("method-*.html"))), 16)
            for file in ("shelf", "introduction", "conclusion", "afterword2", "C53", "T29", "T34"):
                self.assertTrue((out / "reading" / f"{file}.html").is_file())
            self.assertIn("选择一项技术还要选择什么", (out / "reading/7.2.html").read_text(encoding="utf-8"))
            self.assertIn('href="T41.html"', (out / "reading/T29.html").read_text(encoding="utf-8"))
            self.assertIn("C60", ids)
            self.assertTrue((out / "reading" / "index.html").is_file())
            self.assertTrue(all((out / "reading" / f"{item}.html").is_file() for item in ids))
            self.assertNotIn("</script", js.lower())

    def test_invalid_edits_never_published(self):
        changes = [
            lambda x: x["records"][0].update(pdfPage=1),
            lambda x: x["records"][0].update(title="name@example.org"),
            lambda x: x["records"][0].update(scope="<img onerror=x>"),
            lambda x: x["records"][0].update(url="https://a:b@example.org/"),
            lambda x: x["records"][0].update(url="https://example.org/?access_token=test"),
            lambda x: x["records"][0].update(evidenceLinks=[dict(label="复核", url="javascript:void(0)")]),
            lambda x: x["records"][1].update(source="S01"),
            lambda x: x["records"][1].update(id="L01"),
            lambda x: x["sections"][0].update(question=" "),
            lambda x: x["sections"][0]["policy"].append("P99999"),
            lambda x: x["policies"][0].update(id="L01"),
            lambda x: x["items"][0]["classic"].pop(),
            lambda x: x["items"][0]["direct"].append(x["items"][0]["direct"][0]),
            lambda x: x["items"][0]["additionalEvidence"].append("L99999"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "test.json"
            output = Path(tmp) / "data.js"
            output.write_text("original", encoding="utf-8")
            for i, edit in enumerate(changes):
                with self.subTest(change=i):
                    raw = json.loads(build.SOURCE.read_text(encoding="utf-8"))
                    edit(raw)
                    source.write_text(json.dumps(raw), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        build.build(Path(tmp), source)
                    self.assertEqual(output.read_text(encoding="utf-8"), "original")
            source.write_text('{"records":[],"records":[]}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "字段重复"):
                build.compile_catalog(source)


if __name__ == "__main__":
    unittest.main()
