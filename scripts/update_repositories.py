import os
import requests
from datetime import datetime, timezone

USERNAME = "aditya-a24"
README_FILE = "README.md"

START_MARKER = "<!-- REPOSITORIES:START -->"
END_MARKER = "<!-- REPOSITORIES:END -->"


def fetch_repositories():
    url = f"https://api.github.com/users/{USERNAME}/repos"

    params = {
        "per_page": 100,
        "sort": "updated",
        "type": "owner"
    }

    headers = {
        "Accept": "application/vnd.github+json"
    }

    token = os.getenv("GITHUB_TOKEN")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    repositories = response.json()

    return [
        repo for repo in repositories
        if not repo["private"] and not repo["fork"]
    ]


def generate_repository_section(repos):
    stamp = datetime.now(timezone.utc).strftime("%d %b %Y")

    rows = [
        "| Repository | Description | Language | Stars |",
        "|---|---|---|---:|"
    ]

    for repo in repos:
        name = repo["name"]
        description = (repo.get("description") or "No description").replace("|", "\\|")
        language = repo.get("language") or "—"
        stars = repo.get("stargazers_count", 0)

        rows.append(
            f"| [{name}]({repo['html_url']}) | {description} | {language} | ⭐ {stars} |"
        )

    return (
        f"**{len(repos)} public repositories** · Last refreshed: {stamp}\n\n"
        + "\n".join(rows)
    )


def update_readme(section):
    with open(README_FILE, "r", encoding="utf-8") as file:
        content = file.read()

    if START_MARKER not in content or END_MARKER not in content:
        raise ValueError("Repository markers are missing from README.md")

    before, remainder = content.split(START_MARKER, 1)
    _, after = remainder.split(END_MARKER, 1)

    updated_content = (
        before + START_MARKER + "\n"
        + section + "\n"
        + END_MARKER + after
    )

    with open(README_FILE, "w", encoding="utf-8") as file:
        file.write(updated_content)


def main():
    repos = fetch_repositories()

    section = generate_repository_section(repos)

    update_readme(section)

    print(f"Successfully updated {len(repos)} public repositories.")


if __name__ == "__main__":
    main()
