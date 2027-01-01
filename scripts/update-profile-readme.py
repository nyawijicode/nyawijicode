import html
import json
import subprocess
from pathlib import Path

readme_path = Path("README.md")
result = subprocess.run(
    ["gh", "repo", "list", "nyawijicode", "--limit", "100", "--source",
     "--json", "name,url,description,homepageUrl,isFork,isPrivate,primaryLanguage"],
    check=True,
    capture_output=True,
    text=True,
)
repos = json.loads(result.stdout)

# Public repositories with a demo link appear first.
public_repos = [
    repo for repo in repos
    if not repo.get("isPrivate")
    and not repo.get("isFork")
    and repo["name"] != "nyawijicode"
]
public_repos.sort(key=lambda repo: (
    0 if repo.get("homepageUrl") else 1,
    repo["name"].lower(),
))

rows = []
for repo in public_repos:
    title = html.escape(repo["name"])
    description = html.escape(repo.get("description") or "Belum ada deskripsi.")
    language = (repo.get("primaryLanguage") or {}).get("name", "-")
    language = html.escape(language)
    url = html.escape(repo["url"])

    demo = repo.get("homepageUrl")
    demo_link = f'[Buka Demo]({html.escape(demo, quote=True)})' if demo else "-"
    rows.append(f'| [{title}]({url}) | {description} | {language} | {demo_link} |')

body = chr(10).join(rows) if rows else "| - | Belum ada repositori publik. | - | - |"
table = """<!-- PROJECTS:START -->
## Proyek Publik

| Proyek | Ringkasan | Bahasa Utama | Demo |
| --- | --- | --- | --- |
""" + body + chr(10) + "<!-- PROJECTS:END -->"

text = readme_path.read_text()
start_marker = "<!-- PROJECTS:START -->"
end_marker = "<!-- PROJECTS:END -->"
if start_marker in text and end_marker in text:
    start = text.index(start_marker)
    end = text.index(end_marker) + len(end_marker)
    text = text[:start] + table + text[end:]
else:
    text = text.rstrip() + chr(10) * 2 + table + chr(10)

readme_path.write_text(text)
