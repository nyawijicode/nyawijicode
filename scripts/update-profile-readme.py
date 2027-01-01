import html
import json
import os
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

rows = []
for repo in repos:
    if repo.get("isPrivate") or repo.get("isFork"):
        continue
    name = repo["name"]
    if name == "nyawijicode":
        continue

    title = html.escape(name)
    description = html.escape(repo.get("description") or "Belum ada deskripsi.")
    language = (repo.get("primaryLanguage") or {}).get("name", "-")
    language = html.escape(language)
    url = html.escape(repo["url"])

    demo = repo.get("homepageUrl")
    if demo:
        demo_link = f'[Buka Demo]({html.escape(demo, quote=True)})'
    else:
        demo_link = "-"

    rows.append(f'| [{title}]({url}) | {description} | {language} | {demo_link} |')

body = "
".join(rows) if rows else "| - | Belum ada repositori publik. | - | - |"
table = """<!-- PROJECTS:START -->
## Proyek Publik

| Proyek | Ringkasan | Bahasa Utama | Demo |
| --- | --- | --- | --- |
""" + body + "
<!-- PROJECTS:END -->"

text = readme_path.read_text()
start_marker = "<!-- PROJECTS:START -->"
end_marker = "<!-- PROJECTS:END -->"
if start_marker in text and end_marker in text:
    start = text.index(start_marker)
    end = text.index(end_marker) + len(end_marker)
    text = text[:start] + table + text[end:]
else:
    text = text.rstrip() + "

" + table + "
"

readme_path.write_text(text)
