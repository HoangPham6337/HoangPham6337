import os
from datetime import datetime
from html import escape
from get_user_data import (
    fetch_user_data,
    fetch_repo_and_star,
    fetch_last_year_commits,
    fetch_all_commits,
)
from calculate_age import calculate_account_age

USER_TOKEN = os.environ['GITHUB_TOKEN']
USERNAME = os.environ['USER_NAME']


if not USER_TOKEN:
    raise ValueError("❌ Error: Missing required environment variables `GITHUB_TOKEN`.")

if not USERNAME:
    raise ValueError("❌ Error: Missing required environment variables `USER_NAME`.")

GITHUB_API_USER = "https://api.github.com/users/"
GITHUB_API_GRAPHQL = "https://api.github.com/graphql"

try:
    user_data = fetch_user_data(USERNAME)
    total_repos, total_stars = fetch_repo_and_star()
    last_year_commits = fetch_last_year_commits()
    all_time_commits = fetch_all_commits()
    if None in (user_data, total_repos, total_stars, last_year_commits, all_time_commits):
        print("❌ Error: Failed to retrieve necessary data. Exiting.")
        exit(1)
except Exception as e:
    print(f"❌ Failed to fetch GitHub data: {e}")
    exit(1)


# The texts and tools are the ones on https://phamxuanhoang.id.vn: change them there as well.
ABOUT = """My journey into tech started at 12, when I tried to fix a sluggish laptop. Then it was a long journey of trying to make the most out of it. What began as curiosity and frustration soon became a passion for optimization, automation and system design. I always strive to get the most out of the tech we already have.

I believe great software is not about writing more code. It is about writing the right code: lightweight, extendable and maintainable."""

TOOLS = {
    "Languages": {"java": "Java", "python": "Python", "c": "C", "javascript": "JavaScript", "typescript": "TypeScript", "bash": "Bash"},
    "Frontend": {"svelte": "Svelte", "vue": "Vue", "react": "React"},
    "Backend": {"quarkus": "Quarkus", "kafka": "Kafka", "oauth": "OAuth 2.0", "keycloak": "Keycloak", "nodejs": "Node.js"},
    "Data and ML": {"postgresql": "PostgreSQL", "mysql": "MySQL", "redis": "Redis", "mongodb": "MongoDB", "pytorch": "PyTorch", "tensorflow": "TensorFlow"},
    "DevOps": {"linux": "Linux", "docker": "Docker", "jenkins": "Jenkins", "git": "Git", "gitlabci": "GitLab CI", "githubactions": "GitHub Actions", "nginx": "Nginx"},
}
# These logos have a lighter copy, because they disappear on GitHub's dark theme.
DARK_LOGOS = {"bash", "kafka", "keycloak", "mysql", "postgresql", "redis"}


def tool(logo, name):
    image = f'<img src="icons/{logo}.svg" width="20" height="20" align="absmiddle" alt="">'
    if logo in DARK_LOGOS:
        image = f'<picture><source media="(prefers-color-scheme: dark)" srcset="icons/{logo}-dark.svg">{image}</picture>'
    return f"{image}&nbsp;{name.replace(' ', '&nbsp;')}"


def tools_table():
    rows = [
        f'<tr><th align="left">{group}</th><td>{" &nbsp; ".join(tool(*entry) for entry in tools.items())}</td></tr>'
        for group, tools in TOOLS.items()
    ]
    return "\n".join(["<table>", *rows, "</table>"])


def terminal(*sections):
    """Lines up labels and values. An empty line would end the HTML block, so &nbsp; fills it."""
    width = max(len(label) for section in sections for label, _ in section) + 2
    blocks = ["\n".join(f"<b>{label}</b>{' ' * (width - len(label))}{escape(value)}" for label, value in section) for section in sections]
    return "\n&nbsp;\n".join(blocks)


account_age = calculate_account_age(USERNAME)
card = terminal(
    [
        ("Role", "Software Developer"),
        ("City", "Hanoi, Vietnam"),
        ("Focus", "Operating systems, DevOps,"),
        ("", "software optimization,"),
        ("", "applied AI/ML"),
        ("OS", "Arch Linux"),
        ("Hobbies", "Tweaking operating systems,"),
        ("", "coding, music, The Witcher 3"),
    ],
    [
        ("On GitHub", f"{account_age['years']} years, {account_age['days']} days"),
        ("Repositories", f"{total_repos:,}"),
        ("Stars", f"{total_stars:,}"),
        ("Commits", f"{all_time_commits:,}"),
        ("Past year", f"{last_year_commits:,} contributions"),
    ],
).replace("<b></b>", "")

readme_content = f"""# Phạm Xuân Hoàng

**Software Developer** in Hanoi, Vietnam

[Portfolio](https://phamxuanhoang.id.vn) · [LinkedIn](https://www.linkedin.com/in/xuan-hoang-pham) · [Email](mailto:xuanhoangpham.work@gmail.com)

## About me

{ABOUT}

## Languages and tools

{tools_table()}

## GitHub stats

<picture><source media="(prefers-color-scheme: dark)" srcset="avatar-dark.svg"><img src="avatar-light.svg" width="400" align="left" alt="My avatar in ASCII art: a frog in a straw hat, fishing"></picture>

<pre>
<b>{USERNAME.lower()}@github</b>
{"─" * (len(USERNAME) + 7)}
{card}
</pre>

<br clear="all">

<sub>Updated by Jenkins on {datetime.now().strftime("%Y-%m-%d")}.</sub>
"""

try:
    with open("README.md", "w", encoding="utf-8") as file:
        file.write(readme_content)
        print("✅ README.md successfully updated!")
except IOError as e:
    print(f"❌ Failed to write README.md: {e}")
    exit(1)