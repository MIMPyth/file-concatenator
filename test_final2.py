"""Unit tests for final2.py and an end-to-end run of main.py."""

# Test names describe what each test checks, so they need no docstrings.
# pylint: disable=missing-function-docstring

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from final2 import BaseFileHandler, FileConcatenator, log_execution

REPO = Path(__file__).resolve().parent
GREEN = "\033[32m"
WHITE = "\033[37m"
RESET = "\033[0m"


@pytest.fixture(name="workdir")
def fixture_workdir(tmp_path, monkeypatch):
    """Run each test in an empty temporary folder with two input files."""
    monkeypatch.chdir(tmp_path)
    Path("a.txt").write_text("first line", encoding="utf-8")
    Path("b.txt").write_text("second line", encoding="utf-8")
    return tmp_path


def test_log_execution_prints_name_and_returns_result(capsys):
    @log_execution
    def add(x, y):
        return x + y

    assert add(2, 3) == 5
    assert capsys.readouterr().out == "Executing add...\n"


@pytest.mark.parametrize(
    "name, code",
    [("green", GREEN), ("GREEN", GREEN), ("red", "\033[31m"), ("unknown", WHITE)],
)
def test_validate_color(name, code):
    assert BaseFileHandler.validate_color(name) == code


def test_base_handler_str_and_len(workdir):
    handler = BaseFileHandler("a.txt")
    assert str(handler) == "BaseFileHandler for a.txt"
    assert len(handler) == len("first line")
    assert len(BaseFileHandler(str(workdir / "missing.txt"))) == 0


def test_from_file_list_concatenates_files(workdir, capsys):
    concat = FileConcatenator.from_file_list("out.txt", ["a.txt", "b.txt"])
    assert (workdir / "out.txt").read_text(
        encoding="utf-8"
    ) == "first line\nsecond line\n"
    assert concat.content == "Concatenated 2 files into out.txt"
    assert "Executing concatenate_files..." in capsys.readouterr().out


def test_missing_input_files_are_skipped(workdir):
    FileConcatenator.from_file_list("out.txt", ["a.txt", "missing.txt"])
    assert (workdir / "out.txt").read_text(encoding="utf-8") == "first line\n"


@pytest.mark.usefixtures("workdir")
def test_file_line_generator_colours_each_line():
    concat = FileConcatenator.from_file_list(
        "out.txt", ["a.txt", "b.txt"], color="green"
    )
    assert list(concat.file_line_generator()) == [
        f"{GREEN}first line{RESET}",
        f"{GREEN}second line{RESET}",
    ]


def test_add_merges_two_outputs(workdir):
    left = FileConcatenator.from_file_list("left.txt", ["a.txt"])
    right = FileConcatenator.from_file_list("right.txt", ["b.txt"])
    merged = left + right
    assert merged.filename == "merged_left.txt_right.txt.txt"
    assert (workdir / merged.filename).read_text(encoding="utf-8") == (
        "first line\n\nsecond line\n\n"
    )


@pytest.mark.usefixtures("workdir")
def test_add_rejects_other_types():
    concat = FileConcatenator.from_file_list("out.txt", ["a.txt"])
    with pytest.raises(TypeError):
        _ = concat + "not a concatenator"


def test_main_script_end_to_end(tmp_path):
    for name in ("main.py", "final2.py", "text1.txt", "text2.txt"):
        shutil.copy(REPO / name, tmp_path / name)
    result = subprocess.run(
        [sys.executable, "main.py"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Concatenation Complete!" in result.stdout
    assert "Concatenated 2 files into output.txt" in result.stdout
    expected = (REPO / "text1.txt").read_text(encoding="utf-8") + "\n"
    expected += (REPO / "text2.txt").read_text(encoding="utf-8") + "\n"
    assert (tmp_path / "output.txt").read_text(encoding="utf-8") == expected
