from provisioning.username import base_username, unique_username


def test_base_username_is_first_initial_plus_last_name():
    assert base_username("Jane", "Smith") == "jsmith"


def test_base_username_strips_punctuation():
    assert base_username("Conor", "O'Brien") == "cobrien"


def test_unique_username_returns_base_when_free():
    assert unique_username("Jane", "Smith", exists=lambda u: False) == "jsmith"


def test_unique_username_appends_number_on_collision():
    taken = {"jsmith", "jsmith2"}
    result = unique_username("Jane", "Smith", exists=lambda u: u in taken)
    assert result == "jsmith3"


def test_unique_username_raises_when_exhausted():
    import pytest

    with pytest.raises(RuntimeError):
        unique_username("Jane", "Smith", exists=lambda u: True, max_attempts=3)
