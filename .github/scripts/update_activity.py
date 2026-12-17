"""Fill the 'Latest commits' block of README.md with the most recently pushed public repos."""
import json
import os
import re
import urllib.request

USER = "Selimc1"
COUNT = 4
README = os.path.join(os.path.dirname(__file__), "..", "..", "README.md")

req = urllib.request.Request(
    f"https://api.github.com/users/{USER}/repos?type=owner&sort=pushed&per_page=20",
    headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-updater"},
)
token = os.environ.get("GITHUB_TOKEN")
if token:
    req.add_header("Authorization", f"Bearer {token}")
with urllib.request.urlopen(req, timeout=30) as resp:
    repos = json.load(resp)

rows = []
for r in repos:
    if r["private"] or r["fork"] or r["name"].lower() == USER.lower():
        continue
    rows.append(f"[{r['name']}]({r['html_url']}) · {r['pushed_at'][:10]}")
    if len(rows) == COUNT:
        break

block = "<!-- activity starts -->\n" + "<br>\n".join(rows) + "\n<!-- activity ends -->"
with open(README, encoding="utf-8") as f:
    text = f.read()
new = re.sub(r"<!-- activity starts -->.*?<!-- activity ends -->", block, text, flags=re.S)
if new != text:
    with open(README, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)
    print("README updated")
else:
    print("No change")
