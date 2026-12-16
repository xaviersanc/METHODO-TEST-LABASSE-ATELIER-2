import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from futils import FileExplorer

# Arborescence simulée : les chemins présents comme clés sont des dossiers.
TREE = {
    "/": ["home"],
    "/home": ["u"],
    "/home/u": ["docs", "a.txt"],
    "/home/u/docs": ["b.txt"],
    "/home/u/locked": [],
}


class TestFileExplorer(unittest.TestCase):

    def setUp(self):
        self.listdir_failures = {}
        self.isdir_error = None
        mocks = {}
        for target, fake in [
            ("futils.os.path.expanduser", lambda p: "/home/u"),
            ("futils.os.listdir", self.fake_listdir),
            ("futils.os.path.isdir", self.fake_isdir),
        ]:
            patcher = patch(target, side_effect=fake)
            mocks[target] = patcher.start()
            self.addCleanup(patcher.stop)
        self.expanduser = mocks["futils.os.path.expanduser"]

    def fake_listdir(self, path):
        if path in self.listdir_failures:
            raise self.listdir_failures[path]
        return list(TREE[path])

    def fake_isdir(self, path):
        if self.isdir_error:
            raise self.isdir_error
        return path in TREE

    def run_and_capture(self, func, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            func(*args)
        return out.getvalue()

    # ------------------------------------------------------------------
    # initialisation
    # ------------------------------------------------------------------

    def test_starts_in_home_directory(self):
        test = FileExplorer()

        self.assertEqual("/home/u", test.current_path)
        self.assertEqual(["docs", "a.txt"], test.current_directory_contents)
        self.expanduser.assert_called_once_with("~")

    # ------------------------------------------------------------------
    # display_directory_contents
    # ------------------------------------------------------------------

    def test_display_lists_folders_and_files_with_index(self):
        test = FileExplorer()

        printed = self.run_and_capture(test.display_directory_contents)

        self.assertEqual(
            "\nCurrent Directory: /home/u\n"
            + "-" * 50 + "\n"
            "0. 📁 Folder: docs\n"
            "1. 📄 File: a.txt\n",
            printed,
        )

    def test_display_permission_error(self):
        test = FileExplorer()
        self.isdir_error = PermissionError("denied")

        printed = self.run_and_capture(test.display_directory_contents)

        self.assertTrue(printed.endswith("Access denied to this directory.\n"))

    def test_display_unexpected_error(self):
        test = FileExplorer()
        self.isdir_error = RuntimeError("weird")

        printed = self.run_and_capture(test.display_directory_contents)

        self.assertTrue(printed.endswith("Error: weird\n"))

    # ------------------------------------------------------------------
    # navigate
    # ------------------------------------------------------------------

    def test_navigate_into_folder(self):
        test = FileExplorer()

        printed = self.run_and_capture(test.navigate, 0)

        self.assertEqual("/home/u/docs", test.current_path)
        self.assertEqual(["b.txt"], test.current_directory_contents)
        self.assertIn("Current Directory: /home/u/docs", printed)

    def test_navigate_on_file_stays_in_place(self):
        test = FileExplorer()

        printed = self.run_and_capture(test.navigate, 1)

        self.assertEqual("/home/u", test.current_path)
        self.assertEqual("Cannot open file a.txt\n", printed)

    def test_navigate_index_too_high(self):
        test = FileExplorer()

        printed = self.run_and_capture(test.navigate, 2)

        self.assertEqual("/home/u", test.current_path)
        self.assertEqual("Navigation error: invalid index 2\n", printed)

    def test_navigate_negative_index_is_rejected(self):
        test = FileExplorer()

        printed = self.run_and_capture(test.navigate, -2)

        self.assertEqual("/home/u", test.current_path)
        self.assertEqual("Navigation error: invalid index -2\n", printed)

    def test_navigate_failure_keeps_path_and_contents_in_sync(self):
        test = FileExplorer()
        self.listdir_failures["/home/u/docs"] = PermissionError("denied")

        printed = self.run_and_capture(test.navigate, 0)

        self.assertEqual("/home/u", test.current_path)
        self.assertEqual(["docs", "a.txt"], test.current_directory_contents)
        self.assertEqual("Navigation error: denied\n", printed)

    # ------------------------------------------------------------------
    # go_to_parent_directory
    # ------------------------------------------------------------------

    def test_go_to_parent_directory(self):
        test = FileExplorer()

        printed = self.run_and_capture(test.go_to_parent_directory)

        self.assertEqual("/home", test.current_path)
        self.assertEqual(["u"], test.current_directory_contents)
        self.assertIn("Current Directory: /home", printed)

    def test_go_to_parent_directory_at_root_stays_at_root(self):
        test = FileExplorer()
        self.run_and_capture(test.go_to_parent_directory)
        self.run_and_capture(test.go_to_parent_directory)

        self.run_and_capture(test.go_to_parent_directory)

        self.assertEqual("/", test.current_path)
        self.assertEqual(["home"], test.current_directory_contents)

    # ------------------------------------------------------------------
    # subset
    # ------------------------------------------------------------------

    def test_subset_returns_full_paths_in_requested_order(self):
        test = FileExplorer()

        self.assertEqual(["/home/u/a.txt", "/home/u/docs"], test.subset([1, 0]))

    def test_subset_empty_indices(self):
        test = FileExplorer()

        self.assertEqual([], test.subset([]))

    def test_subset_ignores_out_of_range_indices(self):
        test = FileExplorer()

        self.assertEqual(["/home/u/docs"], test.subset([0, 2, 99]))

    def test_subset_ignores_negative_indices(self):
        test = FileExplorer()

        self.assertEqual([], test.subset([-1]))

    def test_subset_first_and_last_index_are_valid(self):
        test = FileExplorer()

        self.assertEqual(["/home/u/docs", "/home/u/a.txt"], test.subset([0, 1]))
