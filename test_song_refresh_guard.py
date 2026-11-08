import unittest

from scripts.check_song_refresh import validate_page, validate_paths

PAGE = '<h1>Keep me</h1><!-- BEGIN_SONGS --><span class="bandhelper_name">Old</span><!-- END_SONGS -->'


class SongGuardTests(unittest.TestCase):
    def test_song_change_allowed(self):
        validate_page(PAGE, PAGE.replace("Old", "New"), ("SONGS",))

    def test_editorial_change_rejected(self):
        with self.assertRaises(ValueError):
            validate_page(PAGE, PAGE.replace("Keep me", "Changed"), ("SONGS",))

    def test_empty_feed_rejected(self):
        with self.assertRaises(ValueError):
            validate_page(PAGE, PAGE.replace('<span class="bandhelper_name">Old</span>', ""), ("SONGS",))

    def test_missing_marker_rejected(self):
        with self.assertRaises(ValueError):
            validate_page(PAGE, PAGE.replace("END_SONGS", "MISSING"), ("SONGS",))

    def test_calendar_changes_rejected(self):
        with self.assertRaises(ValueError):
            validate_paths(["songs.html", "shows.json"])

    def test_expected_paths_allowed(self):
        validate_paths(["songs.html", "cache/songs-all.html", "i-want-my-mtv/index.html"])


if __name__ == "__main__":
    unittest.main()
