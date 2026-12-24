"""Zero-cost, offline tests for story structure and output planning."""
import sys
import pathlib
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from story import build,CHAPTERS

class StoryTests(unittest.TestCase):
    def test_chapters_have_60_scenes(self):
        self.assertEqual(sum(len(shots) for _,shots in CHAPTERS),60)
    def test_preview_is_24_seconds(self):
        story=build("What If You Were Trapped 1,000 Years in the Past?",3)
        self.assertEqual(len(story["shots"]),3)
        self.assertEqual(sum(x["duration"] for x in story["shots"]),24)
    def test_full_film_is_480_seconds(self):
        story=build("What If You Were Trapped 1,000 Years in the Past?",60)
        self.assertEqual(sum(x["duration"] for x in story["shots"]),480)
        self.assertEqual([x["index"] for x in story["shots"]],list(range(1,61)))
    def test_rejects_invalid_topic(self):
        with self.assertRaises(ValueError):
            build("",3)
    def test_unique_scene_titles(self):
        story=build("Past",60)
        self.assertEqual(len({s["title"] for s in story["shots"]}),60)

if __name__=="__main__":
    unittest.main()
