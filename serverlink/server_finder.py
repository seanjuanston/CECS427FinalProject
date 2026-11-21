
def all_users(servers):
    """Return a sorted list of all unique users across every server."""

    users = set()

    for members in servers.values():
        users.update(members)

    return sorted(users)


def filter_servers(servers, user: str) -> list[str]:
    """Return a sorted list of servers that the selected user belongs to."""

    if user not in all_users(servers):
        raise KeyError(f"User '{user}' not found")

    matching_servers = []

    for server, members in servers.items():
        if user in members:
            matching_servers.append(server)

    return sorted(matching_servers)


def servers_by_user(servers) -> dict[str, set[str]]:
    """Return a dictionary mapping each user to their servers."""

    user_servers = {}

    for server, members in servers.items():
        for user in members:
            if user not in user_servers:
                user_servers[user] = set()

            user_servers[user].add(server)

    return user_servers