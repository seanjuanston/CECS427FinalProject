import pytest
from serverlink.server_finder import all_users, filter_servers, servers_by_user


def test_all_users():
    servers = {
        "ServerA": {"Alice", "Bob"},
        "ServerB": {"Alice", "Charlie"},
        "ServerC": {"Bob", "David"}
    }

    result = all_users(servers)

    assert result == ["Alice", "Bob", "Charlie", "David"]


def test_filter_servers():
    servers = {
        "ServerA": {"Alice", "Bob"},
        "ServerB": {"Alice", "Charlie"},
        "ServerC": {"Bob", "David"}
    }

    assert filter_servers(servers, "Alice") == ["ServerA", "ServerB"]
    assert filter_servers(servers, "Bob") == ["ServerA", "ServerC"]
    assert filter_servers(servers, "David") == ["ServerC"]


def test_servers_by_user():
    servers = {
        "ServerA": {"Alice", "Bob"},
        "ServerB": {"Alice", "Charlie"},
        "ServerC": {"Bob", "David"}
    }

    result = servers_by_user(servers)

    expected = {
        "Alice": {"ServerA", "ServerB"},
        "Bob": {"ServerA", "ServerC"},
        "Charlie": {"ServerB"},
        "David": {"ServerC"}
    }

    assert result == expected


def test_filter_servers_unknown_user():
    servers = {
        "ServerA": {"Alice", "Bob"},
        "ServerB": {"Alice", "Charlie"},
        "ServerC": {"Bob", "David"}
    }

    with pytest.raises(KeyError):
        filter_servers(servers, "John")


def test_empty_servers():
    servers = {}

    assert all_users(servers) == []
    assert servers_by_user(servers) == {}

    with pytest.raises(KeyError):
        filter_servers(servers, "Alice")