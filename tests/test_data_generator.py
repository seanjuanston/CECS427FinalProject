from serverlink.data_generator import generate_memberships


def test_same_seed():
    rows1 = generate_memberships(60, 15, seed=427)
    rows2 = generate_memberships(60, 15, seed=427)

    assert rows1 == rows2


def test_different_seeds():
    rows1 = generate_memberships(60, 15, seed=427)
    rows2 = generate_memberships(60, 15, seed=428)

    assert rows1 != rows2


def test_every_user_has_membership():
    rows = generate_memberships(60, 15, seed=427)

    actual_users = {user for user, server in rows}
    expected_users = {f"user{i:03d}" for i in range(1, 61)}

    assert actual_users == expected_users


def test_server_count():
    rows = generate_memberships(60, 15, seed=427)

    servers = {server for user, server in rows}

    assert len(servers) == 15


def test_no_duplicate_memberships():
    rows = generate_memberships(60, 15, seed=427)

    assert len(rows) == len(set(rows))
