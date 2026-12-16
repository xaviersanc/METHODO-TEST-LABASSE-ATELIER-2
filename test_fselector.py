import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import create_autospec

from futils import FileListProvider, FileSelector


class TestFileSelector(unittest.TestCase):

    def new_selector(self, subset_result=None, subset_side_effect=None):
        provider = create_autospec(FileListProvider, spec_set=True)
        provider.subset.return_value = subset_result if subset_result is not None else []
        provider.subset.side_effect = subset_side_effect
        return FileSelector(), provider

    def select(self, selector, indices, provider):
        out = io.StringIO()
        with redirect_stdout(out):
            result = selector.select_files_by_indices(indices, provider)
        return result, out.getvalue()

    # ------------------------------------------------------------------
    # select_files_by_indices
    # ------------------------------------------------------------------

    def test_select_single_index(self):
        selector, provider = self.new_selector(["/d/f0"])

        actual, printed = self.select(selector, "0", provider)

        self.assertEqual(["/d/f0"], actual)
        provider.subset.assert_called_once_with([0])
        self.assertEqual("Selected files:\n - f0\n", printed)

    def test_select_multiple_indices(self):
        selector, provider = self.new_selector(["/d/f0", "/d/f2"])

        actual, printed = self.select(selector, "0,2", provider)

        self.assertEqual(["/d/f0", "/d/f2"], actual)
        provider.subset.assert_called_once_with([0, 2])
        self.assertEqual("Selected files:\n - f0\n - f2\n", printed)

    def test_select_tolerates_spaces_around_indices(self):
        selector, provider = self.new_selector(["/d/f1", "/d/f3"])

        self.select(selector, " 1 , 3 ", provider)

        provider.subset.assert_called_once_with([1, 3])

    def test_select_nothing_found_returns_empty_list(self):
        selector, provider = self.new_selector([])

        actual, printed = self.select(selector, "99", provider)

        self.assertEqual([], actual)
        self.assertEqual("Selected files:\n", printed)

    def test_select_replaces_previous_selection(self):
        selector, provider = self.new_selector(["/d/f0"])
        self.select(selector, "0", provider)
        provider.subset.return_value = ["/d/f1"]

        self.select(selector, "1", provider)

        self.assertEqual(["/d/f1"], selector.get_and_reset())

    def test_select_non_numeric_input(self):
        selector, provider = self.new_selector()

        actual, printed = self.select(selector, "a,b", provider)

        self.assertEqual([], actual)
        provider.subset.assert_not_called()
        self.assertEqual("Invalid input. Please enter valid indices.\n", printed)

    def test_select_empty_input(self):
        selector, provider = self.new_selector()

        actual, printed = self.select(selector, "", provider)

        self.assertEqual([], actual)
        provider.subset.assert_not_called()
        self.assertEqual("Invalid input. Please enter valid indices.\n", printed)

    def test_select_provider_failure(self):
        selector, provider = self.new_selector(subset_side_effect=RuntimeError("boom"))

        actual, printed = self.select(selector, "0", provider)

        self.assertEqual([], actual)
        self.assertEqual("Error selecting files: boom\n", printed)

    # ------------------------------------------------------------------
    # get_and_reset
    # ------------------------------------------------------------------

    def test_get_and_reset_without_selection_returns_empty_list(self):
        selector, _ = self.new_selector()

        self.assertEqual([], selector.get_and_reset())

    def test_get_and_reset_returns_selection_then_empties_it(self):
        selector, provider = self.new_selector(["/d/f0", "/d/f1"])
        self.select(selector, "0,1", provider)

        first = selector.get_and_reset()
        second = selector.get_and_reset()

        self.assertEqual(["/d/f0", "/d/f1"], first)
        self.assertEqual([], second)
