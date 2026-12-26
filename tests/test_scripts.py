#!/usr/bin/env python3
"""Run the skills' scripts against a small local site with planted faults and planted false alarms.

Usage: python3 -m unittest discover tests
Standard library only. Nothing leaves this computer.
"""
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / ".claude/skills"
VERIFY = SKILLS / "technical-seo-audit/scripts/verify_findings.py"
PROBE = SKILLS / "technical-seo-audit/scripts/seo_probe.py"
GROWTH = SKILLS / "segment-growth/scripts/find_opportunities.py"
CRAWLERS = SKILLS / "ai-search-visibility/scripts/check_ai_crawlers.py"

ROBOTS = """User-agent: *
Disallow: /account/
Allow: /account/help

User-agent: OAI-SearchBot
Disallow: /

User-agent: GPTBot
Allow: /
"""


def page(head="", body="<h1>Rooms</h1><p>Some text.</p>"):
    return f"<html><head><title>Rooms</title>{head}</head><body>{body}</body></html>"


# path: (status, extra headers, body). BASE is replaced with the server's address.
SITE = {
    "/robots.txt": (200, {"Content-Type": "text/plain"}, ROBOTS),
    "/": (200, {}, page('<link rel="canonical" href="BASE">')),
    "/wrong-canonical": (200, {}, page('<link rel="canonical" href="BASE/">')),
    "/room": (200, {}, page('<script type="application/ld+json">{"@type":"Product","offers":{"@type":"Offer"}}</script>',
                            "<h1>Room</h1><p>Rent <!-- -->7200<!-- --> INR</p>")),
    "/none": (200, {}, page('<meta name="robots" content="none">')),
    "/header-noindex": (200, {"X-Robots-Tag": "noindex"}, page()),
    "/a": (302, {"Location": "/b"}, ""),
    "/b": (301, {"Location": "/room"}, ""),
    "/loop": (301, {"Location": "/loop"}, ""),
    "/firewall": (403, {}, "Denied"),
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, headers, body = SITE.get(self.path, (404, {}, page()))
        data = body.replace("BASE", f"http://{self.headers['Host']}").encode()
        self.send_response(status)
        for key, value in {"Content-Type": "text/html; charset=utf-8", **headers}.items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def run(script, *args):
    return subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True)


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def verify(self, *findings, root="."):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "findings.json"
            path.write_text(json.dumps({"findings": findings}), encoding="utf-8")
            res = run(VERIFY, path, "--json", "--delay", 0, "--root", root)
        self.assertIn(res.returncode, (0, 1), res.stderr)
        report = json.loads(res.stdout)
        self.assertEqual(report["ready"], res.returncode == 0)
        return report["results"]

    def finding(self, *checks, **changes):
        return {"id": "T-1", "title": "Example", "severity": "P2", "confidence": "confirmed", "evidence": "Seen today",
                "sources": ["G-23"], "fix": "Correct the template", "validate_by": "Request it again",
                "checks": [{"url": self.base + path, "kind": kind, "expect": expect} for path, kind, expect in checks],
                **changes}

    def verdict(self, *checks, **changes):
        return self.verify(self.finding(*checks, **changes))[0]


class VerifyChecks(SiteTest):
    def test_true_and_false_observations(self):
        cases = [
            ("/missing", "status", 404, 200),
            ("/a", "redirect_hops", 2, 1),
            ("/a", "final_url", self.base + "/room", self.base + "/b"),
            ("/", "canonical", self.base + "/", self.base + "/room"),
            ("/wrong-canonical", "canonical", self.base, self.base + "/wrong-canonical"),
            ("/room", "canonical", None, self.base + "/room"),
            ("/none", "noindex", True, False),
            ("/header-noindex", "noindex", True, False),
            ("/room", "noindex", False, True),
            ("/room", "title", "Rooms", "Room"),
            ("/room", "text_contains", "Rent 7200 INR", "Rent 6200 INR"),
            ("/room", "html_lacks", "InStock", "Product"),
            ("/room", "jsonld_type", "Offer", "Hotel"),
            ("/room", "robots_blocks", "OAI-SearchBot", "Googlebot"),
            ("/account/x", "robots_blocks", "ClaudeBot", "GPTBot"),
            ("/account/help", "robots_allows", "ClaudeBot", "OAI-SearchBot"),
        ]
        for path, kind, true, false in cases:
            with self.subTest(path=path, kind=kind):
                self.assertEqual(self.verdict((path, kind, true))["verdict"], "REPRODUCED")
                wrong = self.verdict((path, kind, false))
                self.assertEqual(wrong["verdict"], "NOT REPRODUCED")
                self.assertTrue(wrong["errors"])

    def test_refused_or_failed_requests_prove_nothing(self):
        for check in [("/firewall", "status", 403), ("/firewall", "noindex", True), ("/loop", "canonical", None)]:
            with self.subTest(check=check):
                self.assertEqual(self.verdict(check)["verdict"], "UNVERIFIED")
                self.assertTrue(self.verdict(check)["errors"])
                self.assertFalse(self.verdict(check, confidence="needs access")["errors"])

    def test_files_stay_inside_the_root(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "layout.js").write_text("alternates: { canonical: '/' }")
            good = self.finding(checks=[{"file": "layout.js", "kind": "file_contains", "expect": "canonical:'/'"}])
            outside = self.finding(checks=[{"file": "../../etc/hosts", "kind": "file_contains", "expect": "x"}])
            self.assertEqual(self.verify(good, root=folder)[0]["verdict"], "REPRODUCED")
            self.assertEqual(self.verify(outside, root=folder)[0]["verdict"], "UNVERIFIED")


class VerifyClaims(SiteTest):
    ok = ("/room", "status", 200)

    def errors(self, **changes):
        return " ".join(self.verdict(self.ok, **changes)["errors"])

    def test_clean_finding_passes(self):
        self.assertEqual(self.errors(), "")

    def test_unknown_source(self):
        self.assertIn("G-99", self.errors(sources=["G-99"]))

    def test_promises(self):
        self.assertIn("promise", self.errors(impact="This will increase traffic"))
        self.assertIn("promise", self.errors(fix="Add facts and the page will be cited"))
        self.assertEqual(self.errors(impact="Valid markup does not guarantee a rich result"), "")

    def test_unsourced_percentage(self):
        self.assertIn("impact_source", self.errors(impact="Costs 30% of clicks"))
        self.assertEqual(self.errors(impact="Costs 30% of clicks", impact_source="Search Console, 28 days"), "")

    def test_ai_answers_need_samples(self):
        claim = "The brand is not cited in ChatGPT"
        sample = {"platform": "ChatGPT", "question": "rooms in Pune", "date": "2026-12-26", "runs": 1, "cited": 0}
        self.assertIn("sample", self.errors(title=claim))
        self.assertIn("sample", self.errors(title=claim, sample=sample))
        self.assertEqual(self.errors(title=claim, sample={**sample, "runs": 5}), "")

    def test_index_claims_need_engine_data(self):
        self.assertIn("index claim", self.errors(title="Room pages are not indexed"))
        self.assertEqual(self.errors(title="Room pages are not indexed", manual_evidence="URL Inspection, today"), "")

    def test_risky_fixes_need_approval(self):
        self.assertIn("needs_approval", self.errors(fix="Redirect the old pages"))
        self.assertEqual(self.errors(fix="Redirect the old pages", needs_approval=True), "")

    def test_incomplete_findings(self):
        self.assertIn("missing fix", self.errors(fix=""))
        self.assertIn("needs checks", " ".join(self.verdict()["errors"]))
        self.assertEqual(self.verdict(manual_evidence="Read both pages today")["verdict"], "BY HAND")
        self.assertIn("twice", " ".join(self.verify(self.finding(self.ok), self.finding(self.ok))[1]["errors"]))

    def test_example_is_valid(self):
        example = json.loads(run(VERIFY, "--example").stdout)["findings"][0]
        self.assertFalse(self.verify({**example, "checks": self.finding(self.ok)["checks"]})[0]["errors"])


class OtherScripts(SiteTest):
    def probe(self, path):
        return json.loads(run(PROBE, "--json", self.base + path).stdout)[0]

    def test_probe_faults_and_false_alarms(self):
        self.assertFalse([f for f in self.probe("/")["findings"] if "canonical" in f])
        self.assertTrue([f for f in self.probe("/wrong-canonical")["findings"] if "another URL" in f])
        self.assertIn("noindex is present", self.probe("/none")["findings"])
        self.assertIn("noindex is present", self.probe("/header-noindex")["findings"])
        self.assertIn("redirect chain with 2 hops", self.probe("/a")["findings"])
        self.assertIn("request failed: redirect loop", self.probe("/loop")["findings"])

    def test_crawler_rules(self):
        report = json.loads(run(CRAWLERS, "--json", self.base + "/account/x").stdout)
        verdicts = {c["token"]: c["robots"] for c in report["crawlers"]}
        self.assertEqual([verdicts[t] for t in ("Googlebot", "OAI-SearchBot", "GPTBot")],
                         ["BLOCKED", "BLOCKED", "allowed"])


class Opportunities(unittest.TestCase):
    def run_csv(self, text, *args):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "Queries.csv"
            path.write_text(text, encoding="utf-8-sig")
            return run(GROWTH, path, *args)

    def report(self, text, *args):
        res = self.run_csv(text, "--json", *args)
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    def test_groups_from_a_search_console_export(self):
        rows = ["Top queries,Clicks,Impressions,CTR,Position", '"Example Rentals",900,"1,000",90%,1']
        rows += [f"room type {n},100,1000,10%,5" for n in range(9)]
        rows += ["ignored snippet,10,1000,1%,5", "far away,1,400,0.25%,35", "rare,0,3,0%,8", "top result,300,1000,30%,1.2"]
        report = self.report("\n".join(rows), "--brand", "examplerentals")
        self.assertEqual(report["summary"]["brand_queries"], 1)
        self.assertEqual(report["summary"]["below_minimum"], 1)
        self.assertEqual(report["summary"]["non_brand_clicks"], 1211)
        self.assertEqual([q["query"] for q in report["low_ctr"]], ["ignored snippet"])
        self.assertEqual([q["query"] for q in report["far"]], ["far away"])
        self.assertEqual(len(report["close"]), 10)
        self.assertEqual(report["summary"]["ctr_not_compared"], 1)

    def test_several_pages_for_one_query(self):
        rows = ["query,page,clicks,impressions,position", "pg in pune,/a,5,500,8", "pg in pune,/b,5,500,12",
                "pg in delhi,/a,5,950,8", "pg in delhi,/b,0,50,40"]
        report = self.report("\n".join(rows))
        self.assertEqual([q["query"] for q in report["several_pages"]], ["pg in pune"])
        self.assertEqual(report["several_pages"][0]["position"], 10)

    def test_unreadable_files_are_refused(self):
        self.assertIn("missing columns", self.run_csv("Suchanfragen,Klicks\na,1").stderr)
        self.assertIn("line 2", self.run_csv("query,clicks,impressions,position\na,x,1,1").stderr)
        self.assertEqual(self.run_csv("query,clicks,impressions,position\n").returncode, 2)


if __name__ == "__main__":
    unittest.main()
