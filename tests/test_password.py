from provisioning.password import generate_temp_password


def test_default_length():
    assert len(generate_temp_password()) == 14


def test_contains_each_character_class():
    pw = generate_temp_password(length=20)
    assert any(c.islower() for c in pw)
    assert any(c.isupper() for c in pw)
    assert any(c.isdigit() for c in pw)
    assert any(c in "!@#$%^&*" for c in pw)


def test_never_contains_ambiguous_characters():
    for _ in range(50):
        pw = generate_temp_password()
        assert not any(c in "0O1lI" for c in pw)


def test_passwords_are_not_all_identical():
    passwords = {generate_temp_password() for _ in range(20)}
    assert len(passwords) == 20


def test_rejects_too_short_length():
    import pytest

    with pytest.raises(ValueError):
        generate_temp_password(length=3)
