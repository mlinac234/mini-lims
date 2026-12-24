import pytest

from forms import parse_username


@pytest.mark.parametrize("name", ["luka", "ana.k", "Đuro_2"])
def test_valid_username(name):
    assert parse_username(f" {name} ") == name


@pytest.mark.parametrize("name", ["", "a", "two words", r"..\python.exe app.py"])
def test_invalid_username(name):
    with pytest.raises(ValueError):
        parse_username(name)
