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

    def test_news_catalogue(self):
        source = build.SOURCE.with_name("news.json")
        data = build.compile_news(source, self.records, self.sections)
        issues = {r["id"]: r for r in data["issues"]}
        for i in range(1, 16):
            self.assertIn(f"oa-{i:02}", issues)
        self.assertEqual(issues["oa-15"]["record"], "L513")
        for i in range(1, 21):
            self.assertIn(f"sh-{i:02}", issues)
        self.assertFalse(any(row["source"] == "mail" for row in issues.values()))
        self.assertLess(issues["brief-2025-12-15"]["period"][:4],
                        issues["brief-2025-12-15"]["date"][:4])
        self.assertEqual(issues["oe-2026-02"]["period"], "2026-01 至 02")
        self.assertEqual(issues["eu-2018-12"]["date"], "2018-12-21")

    def test_reject_invalid_news(self):
        source = build.SOURCE.with_name("news.json")
        changes = [
            lambda d: d["sources"][0].update(status="仅订阅"),
            lambda d: d["sources"][0].update(related="http://example.org"),
            lambda d: d["sources"][0].update(url="javascript:void(0)"),
            lambda d: d["sources"][0].update(checked="2026-02-30"),
            lambda d: d["issues"][0].update(sections=["0.0"]),
            lambda d: d["issues"][0].update(title="<img>"),
            lambda d: d["issues"][0].update(date="2027-03-01"),
            lambda d: d["issues"][0].update(source="unknown"),
            lambda d: d["issues"][0].update(record="L99999"),
            lambda d: d["issues"][0].update(period="2025-09 至 08"),
            lambda d: d["issues"][0].update(url=d["issues"][1]["url"] + "#page=1"),
            lambda d: d["issues"].append(dict(d["issues"][0], id="oa-100", url="https://example.org/")),
            lambda d: next(r for r in d["issues"] if r["id"] == "sh-19").update(period="2026-09"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "news.json"
            for i, edit in enumerate(changes):
                with self.subTest(index=i):
                    data = json.loads(source.read_text(encoding="utf-8"))
                    edit(data)
                    dest.write_text(json.dumps(data), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        build.compile_news(dest, self.records, self.sections)

    def test_public_receipts(self):
        file = build.SOURCE.with_name("archive.json")
        data = json.loads(file.read_text(encoding="utf-8"))
        first = data["docs"][0]
        codes = {first["id"]}
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "sample.json"
            for delta in ({"parts": []}, {"url": "private"}, {"key": "../../file"},
                          {"state": "verified"}, {"mdHash": "bad"}, {"units": 0},
                          {"origin": "https://example.org/?token=hidden"}, {"ocr": -1}):
                with self.subTest(delta=delta), self.assertRaises(ValueError):
                    dst.write_text(json.dumps(dict(data, docs=[dict(first, **delta)])), encoding="utf-8")
                    build.compile_archive(dst, codes)

    def test_data_topic_boundaries(self):
        import copy
        compiled = build.build()
        ds = compiled["datasets"]
        self.assertEqual({r["id"] for r in compiled["records"] if r.get("topic") == "data"},
                         {"L614", "L615", "L616"})
        self.assertEqual(len([x for x in ds["metrics"] if x["group"] == "C"]), 18)
        self.assertEqual(len([x for x in ds["metrics"] if x["group"] == "G"]), 29)
        self.assertEqual(sum(len(x["months"]) for x in ds["monthly"]), 5263)
        for mutate in (
            lambda x: x["facts"][0].update(refs=["L272#P0001"]),
            lambda x: x["facts"][0].update(refs=["L614#P0167"]),
            lambda x: x["facts"][2]["values"][0].__setitem__(1, 0),
            lambda x: x["models"][0].update(grade="L9O9"),
            lambda x: x["monthly"][0].update(repo="outside/owner/project"),
            lambda x: x["monthly"][0]["months"].update({"2026-12": 0}),
            lambda x: x["rankmonths"][5]["ids"].reverse(),
        ):
            altered = copy.deepcopy(ds)
            mutate(altered)
            with self.assertRaises(ValueError):
                build.data_library.validate(altered, compiled["records"], compiled["archive"])

    def test_public_stories(self):
        import copy
        import hashlib
        from zipfile import ZipFile

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = build.build(out)
            stories = {s["id"]: s for s in result["stories"]}
            self.assertEqual({s["topic"] for s in stories.values()}, set(build.story_library.TOPICS))
            self.assertGreaterEqual(len({s["section"] for s in stories.values()}), 37)
            with ZipFile(out / "stories" / "COSP-Data-Stories.zip") as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(len(json.loads(archive.read("stories.json"))), len(stories))
                for row in archive.read("SHA256SUMS.txt").decode().splitlines():
                    sha, filename = row.split("  ")
                    self.assertEqual(hashlib.sha256(archive.read(filename)).hexdigest(), sha)
                for k, item in stories.items():
                    md = archive.read(k + ".md").decode()
                    self.assertIn(item["limit"], md)
                    self.assertIn(item["calculation"], md)
                    self.assertTrue(all(ref in md for ref in item["locators"]))
        sample = {k: v for k, v in stories["DS88"].items() if k not in ("theme", "topic", "sectionTitle")}
        for patch in ({"locators": ["L615#P0153"]}, {"sources": ["L613"]}, {"section": "99.5"},
                      {"tables": ["G01"]}, {"notes": "test"}, {"title": "<b>title</b>"}):
            with self.assertRaises(ValueError):
                build.story_library.inspect_story({**sample, **patch}, result, build.HIDDEN)
        changed = copy.deepcopy(stories)
        changed["DS88"]["chart"]["rows"][0][1] = "125"
        with self.assertRaises(ValueError):
            build.story_library.audit(changed, result["datasets"])

    def test_static_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "public"
            build.build(out)
            js = (out / "data.js").read_text(encoding="utf-8")
            self.assertTrue(js.startswith("window.CATALOG=") and js.endswith(";\n"))
            payload = json.loads(js[len("window.CATALOG="):-2])
            news = payload.pop("news")
            self.assertEqual(len(news["issues"]), len({r["url"] for r in news["issues"]}))
            ds = payload.pop("datasets")
            self.assertEqual(len(ds["metrics"]), 55)
            self.assertEqual(len(ds["models"]), 889)
            archive = payload.pop("archive")
            self.assertGreater(len(archive["docs"]), 0)
            self.assertEqual(len(archive["hash"]), 64)
            self.assertGreaterEqual(len(payload.pop("stories")), 100)
            ids = payload.pop("readingIds")
            edition = payload.pop("primer")
            self.assertEqual(edition["edition"], "COSP-20261225-308")
            self.assertEqual(set(edition["readingPages"]), set(ids))
            chapters = [c for group in edition["parts"] for c in group["chapters"]]
            sections = [s for ch in chapters for s in ch["sections"]]
            self.assertEqual((len(chapters), len(sections)), (16, 49))
            self.assertEqual({key for s in sections for key in s["related"]},
                             {s["id"] for s in self.data["sections"]})
            intro = (out / "reading/introduction.html").read_text(encoding="utf-8")
            self.assertIn("五、开源创新的基本规律", intro)
            self.assertEqual(intro.count('<section class="leaf"'), 6)
            self.assertNotIn("cycle.svg", intro)
            for ref in "①②③④⑤⑥⑦⑧⑨":
                self.assertEqual(intro.count(ref), 2, ref)
                self.assertIn("<aside>" + ref, intro)
            self.assertEqual((out / "reading/afterword2.html").read_text(encoding="utf-8").count("<table>"), 2)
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
