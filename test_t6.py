"""Track 6 validation tests for EP007 to EP015. Stdlib only."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
EPISODES = [
    ("day02", "EP007"), ("day02", "EP008"), ("day02", "EP009"),
    ("day04", "EP010"), ("day04", "EP011"), ("day04", "EP012"),
    ("day05", "EP013"), ("day05", "EP014"), ("day05", "EP015"),
]
INDUSTRIES = [
    "Oil", "Shipping / Ports", "Aircraft MRO", "Aerospace", "Telecommunication",
    "Space / Mission Control", "Yachts", "Resorts", "Hotels", "Fashion", "Retail",
    "Medical AI", "Energy Storage / Transmission", "Travel / Tourism", "Restaurants",
    "Surveillance / Flight Tracking", "UAV / Drone", "Defence Electronics",
]
MEDIA = ["LinkedIn text", "Instagram still/carousel", "video script"]


def read_ep(day, ep):
    path = os.path.join(ROOT, day, ep + ".md")
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def scene_text(text):
    m = re.search(r"## Scene script\n(.*?)\n## Shot list", text, re.S)
    return m.group(1) if m else ""


class TestTrack6(unittest.TestCase):
    def test_all_episode_files_exist(self):
        for day, ep in EPISODES:
            path = os.path.join(ROOT, day, ep + ".md")
            self.assertTrue(os.path.isfile(path), "missing %s" % path)

    def test_scene_script_word_count(self):
        for day, ep in EPISODES:
            text = read_ep(day, ep)
            words = re.findall(r"\b[\w'-]+\b", scene_text(text))
            self.assertGreaterEqual(len(words), 900, "%s has %d scene words" % (ep, len(words)))

    def test_episode_metadata_and_order(self):
        numbers = []
        for day, ep in EPISODES:
            text = read_ep(day, ep)
            self.assertIn("# %s - " % ep, text)
            self.assertIn("Season One: THE SOVEREIGN GRID - The Silent Handover", text)
            self.assertIn("Day: %s" % day[-2:], text)
            m = re.search(r"Industries: (.+)", text)
            self.assertTrue(m, "missing Industries line in %s" % ep)
            industries = [x.strip() for x in m.group(1).split(",")]
            self.assertEqual(len(industries), 3, "%s needs 3 industries" % ep)
            for ind in industries:
                self.assertIn(ind, INDUSTRIES, "%s bad industry %s" % (ep, ind))
            self.assertRegex(text, r"Fusion reason: shared-(buyer|data|revenue)\.")
            self.assertIn("Cast rule: faceless.", text)
            self.assertIn("No on-camera chief, no chief voice, no founder face", text)
            numbers.append(int(ep[2:]))
        self.assertEqual(numbers, list(range(7, 16)))

    def test_faceless_scene_cast(self):
        for day, ep in EPISODES:
            body = scene_text(read_ep(day, ep)).lower()
            for banned in ["chief", "founder", "ceo", "chairman"]:
                self.assertNotIn(banned, body, "%s has banned cast word %s" % (ep, banned))

    def test_shot_list_and_visual_spec(self):
        for day, ep in EPISODES:
            text = read_ep(day, ep)
            self.assertIn("## Shot list and visual spec", text)
            block = text.split("## Shot list and visual spec", 1)[1].split("## Narrator VO draft", 1)[0]
            rows = [line for line in block.splitlines() if line.startswith("|") and "---" not in line]
            header = rows[0].lower()
            for col in ["framing", "lens", "light", "palette", "hero frame"]:
                self.assertIn(col, header, "%s missing %s in shot list" % (ep, col))
            scenes = re.findall(r"^SCENE (\d+)", scene_text(text), re.M)
            self.assertGreaterEqual(len(rows) - 1, len(scenes),
                                    "%s has %d scenes but %d shot specs" % (ep, len(scenes), len(rows) - 1))

    def test_vo_and_social_plan(self):
        for day, ep in EPISODES:
            text = read_ep(day, ep)
            self.assertIn("## Narrator VO draft", text)
            vo = text.split("## Narrator VO draft", 1)[1].split("## 3-post social cutdown plan", 1)[0]
            self.assertGreaterEqual(len(vo.split()), 60, "%s VO draft is short" % ep)
            self.assertIn("## 3-post social cutdown plan", text)
            social = text.split("## 3-post social cutdown plan", 1)[1].split("## Sources cited", 1)[0]
            for media in MEDIA:
                self.assertIn(media, social, "%s missing social media type %s" % (ep, media))
            self.assertIn("Sources cited", text)
            sources = text.split("## Sources cited", 1)[1]
            self.assertIn("https://", sources)
            self.assertGreaterEqual(sources.count("NASA") + sources.count("MIT-BIH") +
                                    sources.count("UCI") + sources.count("Tox21") +
                                    sources.count("IBM") + sources.count("Kaggle"), 1)

    def test_no_em_dash(self):
        for day, ep in EPISODES:
            text = read_ep(day, ep)
            self.assertNotIn("\u2014", text, "em dash in %s" % ep)
        for base, _, files in os.walk(ROOT):
            if ".git" in base:
                continue
            for name in files:
                if name.endswith((".md", ".py", ".sh")):
                    with open(os.path.join(base, name), "rb") as fh:
                        self.assertNotIn(b"\xe2\x80\x94", fh.read(), "em dash in %s" % name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
