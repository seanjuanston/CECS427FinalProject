"""Count and rank users by shared server membership.

Owner: Jesse
"""

from __future__ import annotations

def shared_server_counts(
    servers: dict[str, set[str]], user: str
) -> dict[str, int]:
    """Return positive shared-server counts for every user except `user`.

    Accepts the server-to-members dictionary returned by data_loader.
    Raises KeyError if the selected user does not belong to any server.
    An existing user with no shared memberships returns an empty dictionary.
    """
    counts: dict[str, int] = {}
    found = False

    for members in servers.values():
        if user not in members:
            continue

        found = True
        for other in members:
            if other != user:
                counts[other] = counts.get(other, 0) + 1

    if not found:
        raise KeyError(user)

    return counts


def rank_users(
    counts: dict[str, int], top_k: int | None = None
) -> list[tuple[str, int]]:
    """Sort by descending shared count, then ascending username for ties.

    None returns every result; zero returns no results. Negative limits
    raise ValueError. Usernames are compared exactly, including case.
    """
    if top_k is not None and top_k < 0:
        raise ValueError("top_k must be nonnegative or None")

    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ranked if top_k is None else ranked[:top_k]
