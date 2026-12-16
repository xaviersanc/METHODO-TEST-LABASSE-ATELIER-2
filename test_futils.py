import unittest
from unittest.mock import MagicMock, call, create_autospec

from futils import FileSelection, UserInterface, FileSystem, FileManager


class TestFManager(unittest.TestCase):

    def new_file_manager(
        self,
        selected_files=None,
        fs_delete_side_effect=None,
        fs_copy_side_effect=None,
        fs_move_side_effect=None,
        sel_side_effect=None,
    ) -> FileManager:
        sel = create_autospec(FileSelection, spec_set=True)
        fs = create_autospec(FileSystem, spec_set=True)
        ui = create_autospec(UserInterface, spec_set=True)

        fs.delete = MagicMock(side_effect=fs_delete_side_effect, return_value=None)
        fs.copy = MagicMock(side_effect=fs_copy_side_effect, return_value=None)
        fs.move = MagicMock(side_effect=fs_move_side_effect, return_value=None)

        sel.get_and_reset = MagicMock(
            side_effect=sel_side_effect, return_value=selected_files or []
        )
        return FileManager(sel, fs, ui)

    # ------------------------------------------------------------------
    # delete_files
    # ------------------------------------------------------------------

    def test_delete_empty_list(self):
        test = self.new_file_manager(selected_files=[])

        actual = test.delete_files()

        self.assertEqual(0, actual)
        self.assertEqual(0, test.fs.delete.call_count)
        test.ui.error.assert_not_called()

    def test_delete_singlefile_list(self):
        test = self.new_file_manager(["file1"])

        actual = test.delete_files()

        self.assertEqual(1, actual)
        test.fs.delete.assert_called_once_with("file1")
        test.ui.error.assert_not_called()

    def test_delete_multiplefile_list(self):
        test = self.new_file_manager(["file1", "file2", "file3"])

        actual = test.delete_files()

        self.assertEqual(3, actual)
        self.assertEqual(
            [call("file1"), call("file2"), call("file3")],
            test.fs.delete.call_args_list,
        )
        test.ui.error.assert_not_called()

    def test_delete_with_exception(self):
        test = self.new_file_manager(
            selected_files=["file1"],
            fs_delete_side_effect=Exception("Delete failed"),
        )

        actual = test.delete_files()

        self.assertEqual(0, actual)
        test.ui.error.assert_called_once_with("Delete: Delete failed")
        test.fs.delete.assert_called_once_with("file1")

    def test_delete_stops_at_first_error_and_counts_successes(self):
        test = self.new_file_manager(
            selected_files=["file1", "file2", "file3"],
            fs_delete_side_effect=[None, PermissionError("denied"), None],
        )

        actual = test.delete_files()

        self.assertEqual(1, actual)
        self.assertEqual(
            [call("file1"), call("file2")], test.fs.delete.call_args_list
        )
        test.ui.error.assert_called_once_with("Delete: denied")

    def test_delete_selection_failure(self):
        test = self.new_file_manager(sel_side_effect=RuntimeError("no selection"))

        actual = test.delete_files()

        self.assertEqual(0, actual)
        test.fs.delete.assert_not_called()
        test.ui.error.assert_called_once_with("Delete: no selection")

    def test_delete_does_not_touch_copy_nor_move(self):
        test = self.new_file_manager(["file1"])

        test.delete_files()

        test.fs.copy.assert_not_called()
        test.fs.move.assert_not_called()

    # ------------------------------------------------------------------
    # copy_files
    # ------------------------------------------------------------------

    def test_copy_empty_list(self):
        test = self.new_file_manager(selected_files=[])

        actual = test.copy_files("dest")

        self.assertEqual(0, actual)
        test.fs.copy.assert_not_called()
        test.ui.error.assert_not_called()

    def test_copy_singlefile_list(self):
        test = self.new_file_manager(["file1"])

        actual = test.copy_files("dest")

        self.assertEqual(1, actual)
        test.fs.copy.assert_called_once_with("file1", "dest")
        test.ui.error.assert_not_called()

    def test_copy_multiplefile_list(self):
        test = self.new_file_manager(["file1", "file2", "file3"])

        actual = test.copy_files("dest")

        self.assertEqual(3, actual)
        self.assertEqual(
            [call("file1", "dest"), call("file2", "dest"), call("file3", "dest")],
            test.fs.copy.call_args_list,
        )
        test.ui.error.assert_not_called()

    def test_copy_path_with_spaces_and_accents(self):
        test = self.new_file_manager(["/home/élève/mon fichier.txt"])

        actual = test.copy_files("/tmp/dossier cible")

        self.assertEqual(1, actual)
        test.fs.copy.assert_called_once_with(
            "/home/élève/mon fichier.txt", "/tmp/dossier cible"
        )

    def test_copy_with_exception(self):
        test = self.new_file_manager(
            selected_files=["file1"],
            fs_copy_side_effect=Exception("Copy failed"),
        )

        actual = test.copy_files("dest")

        self.assertEqual(0, actual)
        test.ui.error.assert_called_once_with("Copy: Copy failed")
        test.fs.copy.assert_called_once_with("file1", "dest")

    def test_copy_stops_at_first_error_and_counts_successes(self):
        test = self.new_file_manager(
            selected_files=["file1", "file2", "file3"],
            fs_copy_side_effect=[None, FileNotFoundError("missing"), None],
        )

        actual = test.copy_files("dest")

        self.assertEqual(1, actual)
        self.assertEqual(
            [call("file1", "dest"), call("file2", "dest")],
            test.fs.copy.call_args_list,
        )
        test.ui.error.assert_called_once_with("Copy: missing")

    def test_copy_selection_failure(self):
        test = self.new_file_manager(sel_side_effect=RuntimeError("no selection"))

        actual = test.copy_files("dest")

        self.assertEqual(0, actual)
        test.fs.copy.assert_not_called()
        test.ui.error.assert_called_once_with("Copy: no selection")

    def test_copy_rejects_empty_destination(self):
        test = self.new_file_manager(["file1"])

        actual = test.copy_files("")

        self.assertEqual(0, actual)
        test.fs.copy.assert_not_called()
        test.ui.error.assert_called_once_with("Copy: destination required")

    def test_copy_rejects_none_destination(self):
        test = self.new_file_manager(["file1"])

        actual = test.copy_files(None)

        self.assertEqual(0, actual)
        test.fs.copy.assert_not_called()
        test.ui.error.assert_called_once_with("Copy: destination required")

    def test_copy_does_not_touch_move_nor_delete(self):
        test = self.new_file_manager(["file1"])

        test.copy_files("dest")

        test.fs.move.assert_not_called()
        test.fs.delete.assert_not_called()

    # ------------------------------------------------------------------
    # move_files
    # ------------------------------------------------------------------

    def test_move_empty_list(self):
        test = self.new_file_manager(selected_files=[])

        actual = test.move_files("dest")

        self.assertEqual(0, actual)
        test.fs.move.assert_not_called()
        test.ui.error.assert_not_called()

    def test_move_singlefile_list(self):
        test = self.new_file_manager(["file1"])

        actual = test.move_files("dest")

        self.assertEqual(1, actual)
        test.fs.move.assert_called_once_with("file1", "dest")
        test.ui.error.assert_not_called()

    def test_move_multiplefile_list(self):
        test = self.new_file_manager(["file1", "file2", "file3"])

        actual = test.move_files("dest")

        self.assertEqual(3, actual)
        self.assertEqual(
            [call("file1", "dest"), call("file2", "dest"), call("file3", "dest")],
            test.fs.move.call_args_list,
        )
        test.ui.error.assert_not_called()

    def test_move_path_with_spaces_and_accents(self):
        test = self.new_file_manager(["/home/élève/mon fichier.txt"])

        actual = test.move_files("/tmp/dossier cible")

        self.assertEqual(1, actual)
        test.fs.move.assert_called_once_with(
            "/home/élève/mon fichier.txt", "/tmp/dossier cible"
        )

    def test_move_with_exception(self):
        test = self.new_file_manager(
            selected_files=["file1"],
            fs_move_side_effect=Exception("Move failed"),
        )

        actual = test.move_files("dest")

        self.assertEqual(0, actual)
        test.ui.error.assert_called_once_with("Move: Move failed")
        test.fs.move.assert_called_once_with("file1", "dest")

    def test_move_stops_at_first_error_and_counts_successes(self):
        test = self.new_file_manager(
            selected_files=["file1", "file2", "file3"],
            fs_move_side_effect=[None, OSError("disk full"), None],
        )

        actual = test.move_files("dest")

        self.assertEqual(1, actual)
        self.assertEqual(
            [call("file1", "dest"), call("file2", "dest")],
            test.fs.move.call_args_list,
        )
        test.ui.error.assert_called_once_with("Move: disk full")

    def test_move_selection_failure(self):
        test = self.new_file_manager(sel_side_effect=RuntimeError("no selection"))

        actual = test.move_files("dest")

        self.assertEqual(0, actual)
        test.fs.move.assert_not_called()
        test.ui.error.assert_called_once_with("Move: no selection")

    def test_move_rejects_empty_destination(self):
        test = self.new_file_manager(["file1"])

        actual = test.move_files("")

        self.assertEqual(0, actual)
        test.fs.move.assert_not_called()
        test.ui.error.assert_called_once_with("Move: destination required")

    def test_move_rejects_none_destination(self):
        test = self.new_file_manager(["file1"])

        actual = test.move_files(None)

        self.assertEqual(0, actual)
        test.fs.move.assert_not_called()
        test.ui.error.assert_called_once_with("Move: destination required")

    def test_move_does_not_touch_copy_nor_delete(self):
        test = self.new_file_manager(["file1"])

        test.move_files("dest")

        test.fs.copy.assert_not_called()
        test.fs.delete.assert_not_called()
