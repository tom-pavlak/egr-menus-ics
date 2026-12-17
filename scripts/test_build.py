"""Exercise the site build without contacting Health-e Pro."""

import shutil
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

import build


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.feeds = []
        self.downloads = []

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href", "")
        if tag == "a" and href.endswith(".ics"):
            self.downloads.append(href)
        if tag == "input" and "readonly" in dict(attrs):
            self.feeds.append(dict(attrs)["value"].removeprefix("https://example.org/site/"))


def export(command, **kwargs):
    path = Path(command[command.index("--output") + 1])
    if path.name == "lakeside-lunch.ics" and "--menu-id" not in command:
        return CompletedProcess(command, 1, stderr="choose one with --menu-id\n")
    path.write_text(command[command.index("--calendar-name") + 1])
    return CompletedProcess(command, 0)


class BuildTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        shutil.copytree(build.ROOT / "docs", root / "docs")
        self.enterContext(patch.object(build, "ROOT", root))
        self.site = root / "_site"

    @patch("build.subprocess.run", side_effect=export)
    @patch.dict("os.environ", {"SITE_URL": "https://example.org/site/"})
    def test_page_matches_export(self, run):
        build.build_site()
        html = (self.site / "index.html").read_text()
        self.assertNotIn("{{UPDATED}}", html)
        self.assertTrue((self.site / "lunchbox.webp").is_file())
        links = Links()
        links.feed(html)
        self.assertEqual(links.downloads, [])
        self.assertEqual(len(links.feeds), 8)
        self.assertCountEqual([self.site / href for href in links.feeds],
                              (self.site / "feeds").glob("*.ics"))
        self.assertEqual((self.site / "feeds/lakeside-lunch.ics").read_text(), "Lakeside Lunch")
        for call in run.call_args_list:
            self.assertNotIn("--prefix", call.args[0])
        retries = [call.args[0][-2:] for call in run.call_args_list if "--menu-id" in call.args[0]]
        self.assertEqual(retries, [["--menu-id", "137622"]])

    @patch("build.subprocess.run", return_value=CompletedProcess([], 1, stderr="offline"))
    def test_failed_refresh_keeps_previous_site(self, run):
        self.site.mkdir()
        index = self.site / "index.html"
        index.write_text("previous")
        with self.assertRaisesRegex(RuntimeError, "offline"):
            build.build_site()
        self.assertEqual(index.read_text(), "previous")
