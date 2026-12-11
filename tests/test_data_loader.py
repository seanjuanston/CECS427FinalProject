import pytest

from pathlib import Path

from serverlink.data_loader import data_loader, load_memberships

from conftest import SMALL

DATA = Path(__file__).resolve().parents[1] / "data"

def test_load_small_dataset(tmp_path):
    csv_file = tmp_path / "small.csv"
    csv_file.write_text(
        "user,server\n"
        "alice,CECS427\n"
        "bob,CECS427\n"
        "alice,CECS491\n",
        encoding="utf-8",
    )

    result = data_loader(str(csv_file))

    assert result == {
        "CECS427": {"alice", "bob"},
        "CECS491": {"alice"},
    }
    
def test_malformed(tmp_path):
    csv_file = tmp_path / "small.csv"
    csv_file.write_text(
        "user,server\n"
        "\n"
        " alice , CECS427 \n"
        "alice,CECS427\n"
        "bob,CECS427\n"
        "carol,\n"         
        ",CECS491\n"       
        "dave,CECS491\n",
        encoding="utf-8",
    )

    result = data_loader(str(csv_file))

    assert result == {
        "CECS427": {"alice", "bob"},
        "CECS491": {"dave"},
    }
    
#missng file
def test_missing_file_raises_file_not_found_error(tmp_path):
    missing_file = tmp_path/ "does_not_exist.csv"
    with pytest.raises(FileNotFoundError):
        data_loader(str(missing_file))

# missing Column
def test_missing_column_raises_value_error(tmp_path):
    csv_file = tmp_path/ "missing_column.csv"
    csv_file.write_text(
        "user,channel\n"
        "alice,CECS427\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        data_loader(str(csv_file))

#empty file
def test_empty_file_raises_value_error(tmp_path):
    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("", encoding="utf-8")

    with pytest.raises(ValueError):
        data_loader(str(csv_file))
        
#header only    
def test_header_only_file_raises_value_error(tmp_path):
    csv_file = tmp_path / "header_only.csv"
    csv_file.write_text("user,server\n", encoding="utf-8")

    with pytest.raises(ValueError):
        data_loader(str(csv_file))


# Section 7: the real sample files.
def test_sample_small_csv_equals_small():
    assert load_memberships(str(DATA / "sample_small.csv")) == SMALL


def test_sample_malformed_csv_loads_cleanly():
    # Blank lines, duplicates, padded names, and an empty server are all handled.
    assert load_memberships(str(DATA / "sample_malformed.csv")) == SMALL


def test_header_any_case_and_order(tmp_path):
    csv_file = tmp_path / "reordered.csv"
    csv_file.write_text("Server,USER\nCECS427,alice\n", encoding="utf-8")
    assert load_memberships(str(csv_file)) == {"CECS427": {"alice"}}


def test_data_loader_is_same_function():
    assert data_loader is load_memberships