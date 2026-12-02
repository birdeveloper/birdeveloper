"""Refresh the 'Latest articles' list in README.md from gorkemkara.net/feed.xml."""
import html
import re
import urllib.request
import xml.etree.ElementTree as ET

FEED = "https://gorkemkara.net/feed.xml"
README = "README.md"
COUNT = 5
START, END = "<!-- BLOG-POST-LIST:START -->", "<!-- BLOG-POST-LIST:END -->"

req = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme-updater"})
root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
items = root.findall("./channel/item")[:COUNT]
lines = []
for it in items:
    title = html.unescape((it.findtext("title") or "").strip()).replace("[", "(").replace("]", ")")
    link = (it.findtext("link") or "").strip()
    if title and link.startswith("https://gorkemkara.net/"):
        lines.append(f"- [{title}]({link})")
if not lines:
    raise SystemExit("feed returned no items, README left as is")

text = open(README, encoding="utf-8").read()
new = re.sub(
    re.escape(START) + r".*?" + re.escape(END),
    START + "\n" + "\n".join(lines) + "\n" + END,
    text,
    flags=re.S,
)
if new != text:
    open(README, "w", encoding="utf-8").write(new)
    print("README updated")
else:
    print("no change")
