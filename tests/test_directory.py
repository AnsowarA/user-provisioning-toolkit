from provisioning.password import generate_temp_password


def test_create_and_find_user(directory):
    assert not directory.user_exists("testuser1")
    directory.create_user(
        username="testuser1",
        first_name="Test",
        last_name="User1",
        department="engineering",
        title="Engineer",
        password=generate_temp_password(),
    )
    assert directory.user_exists("testuser1")
    user = directory.get_user("testuser1")
    assert user["mail"] == "testuser1@example.test"


def test_add_and_list_group_membership(directory):
    directory.create_user(
        username="testuser2", first_name="Test", last_name="User2",
        department="sales", title="Rep", password=generate_temp_password(),
    )
    directory.add_to_group("testuser2", "all-staff")
    directory.add_to_group("testuser2", "sales")
    assert set(directory.groups_for("testuser2")) == {"all-staff", "sales"}


def test_remove_from_group(directory):
    directory.create_user(
        username="testuser3", first_name="Test", last_name="User3",
        department="finance", title="Analyst", password=generate_temp_password(),
    )
    directory.add_to_group("testuser3", "all-staff")
    directory.remove_from_group("testuser3", "all-staff")
    assert directory.groups_for("testuser3") == []


def test_disable_user(directory):
    directory.create_user(
        username="testuser4", first_name="Test", last_name="User4",
        department="engineering", title="Engineer", password=generate_temp_password(),
    )
    assert not directory.is_disabled("testuser4")
    directory.disable_user("testuser4")
    assert directory.is_disabled("testuser4")
