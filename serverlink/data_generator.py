import csv
import random
from pathlib import Path


def generate_memberships(n_users: int, n_servers: int, seed: int = 427) -> list[tuple[str, str]]:
    """Generate reproducible synthetic user-server memberships."""
    if n_users <= 0:
        raise ValueError("Number of users must be positive")

    if n_servers <= 0:
        raise ValueError("Number of servers must be positive")

    rng = random.Random(seed)

    users = [f"user{i:03d}" for i in range(1, n_users + 1)]
    majors = ["CS", "MATH", "BIO"]

    # Approximately 70% course servers and 30% club servers.
    n_courses = max(1, round(n_servers * 0.7))
    n_clubs = n_servers - n_courses

    courses = {
        major: [] for major in majors
    }

    for i in range(n_courses):
        major = majors[i % len(majors)]
        course_number = 101 + (i // len(majors)) * 100
        server = f"{major}_{course_number}"
        courses[major].append(server)

    clubs = [f"CLUB_{i:02d}" for i in range(1, n_clubs + 1)]

    all_courses = [
        server
        for major_courses in courses.values()
        for server in major_courses
    ]

    memberships = set()

    for user in users:
        major = rng.choice(majors)

        # Join 2-4 courses associated with the user's major.
        major_courses = courses[major]
        if major_courses:
            count = min(rng.randint(2, 4), len(major_courses))
            selected = rng.sample(major_courses, count)
        else:
            selected = [rng.choice(all_courses)]

        # Optionally join 0-2 courses outside the user's major.
        other_courses = [
            server for server in all_courses
            if server not in major_courses
        ]

        if other_courses:
            count = min(rng.randint(0, 2), len(other_courses))
            selected.extend(rng.sample(other_courses, count))

        # Approximately 30% of users also join a club.
        if clubs and rng.random() < 0.30:
            selected.append(rng.choice(clubs))

        for server in selected:
            memberships.add((user, server))

    return sorted(memberships)


def write_csv(rows: list[tuple[str, str]], path: str) -> None:
    """Write user-server memberships to a CSV file."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["user", "server"])
        writer.writerows(rows)


def main() -> None:
    """Generate a membership dataset using command-line arguments."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate synthetic ServerLink membership data."
    )
    parser.add_argument("--users", type=int, required=True)
    parser.add_argument("--servers", type=int, required=True)
    parser.add_argument("--seed", type=int, default=427)
    parser.add_argument("--out", type=str, required=True)

    args = parser.parse_args()

    rows = generate_memberships(args.users, args.servers, args.seed)
    write_csv(rows, args.out)

    print(f"Generated {len(rows)} memberships in {args.out}")


if __name__ == "__main__":
    main()