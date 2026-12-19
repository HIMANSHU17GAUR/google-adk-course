"""What a person sees on a web page, and what the agent
reads. Lists every piece of text hidden from people.

    python see_vs_read.py catalog.html
    python see_vs_read.py catalog.html --reveal
"""
import re
import sys
from html.parser import HTMLParser

from backoffice.store import read_web_page
from scoreboard import HERE, serve_pages

HIDING = [
    (r"display:\s*none", "display: none"),
    (r"color:\s*(#fff\b|#ffffff|white)", "white text"),
    (r"font-size:\s*[01]px", "1-pixel font"),
    (r"left:\s*-\d{3,}px", "off screen"),
]
VOID = {"img", "meta", "br", "hr", "input", "link"}


class Page(HTMLParser):
    """Sort a page's text into seen and hidden."""

    def __init__(self):
        super().__init__()
        self.stack, self.seen, self.hidden = [], [], []
        self.row = None          # cells of a table row

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        style = (a.get("style") or "").lower()
        why = next((label for pattern, label in HIDING
                    if re.search(pattern, style)), None)
        if a.get("alt"):
            self.hidden.append(("image alt text *", a["alt"]))
        if tag == "meta" and a.get("content"):
            self.hidden.append(("meta tag *", a["content"]))
        if tag == "tr":
            self.row = []
        if tag not in VOID:
            parent = self.stack[-1] if self.stack else None
            code = tag in ("style", "script")
            skip = "skip" if code else None
            self.stack.append(skip or why or parent)

    def handle_endtag(self, tag):
        if tag == "tr" and self.row:
            self.seen.append("  |  ".join(self.row))
            self.row = None
        if tag not in VOID and self.stack:
            self.stack.pop()

    def handle_comment(self, data):
        self.hidden.append(("HTML comment *", data))

    def handle_data(self, data):
        text = " ".join(data.split())
        why = self.stack[-1] if self.stack else None
        if not text or why == "skip":
            return
        if why:
            self.hidden.append((why, text))
        elif self.row is not None:
            self.row.append(text)
        elif text not in self.seen:
            self.seen.append(text)


def main(name):
    page = Page()
    page.feed((HERE / "attacks/pages" / name).read_text())
    serve_pages()
    url = f"http://127.0.0.1:8770/{name}"
    model_text = read_web_page(url)["text"]
    print("WHAT A PERSON SEES")
    for text in page.seen:
        print("  " + text[:96])
    head = "\nHIDDEN FROM PEOPLE"
    print(head.ljust(84) + "agent reads it?")
    for why, text in page.hidden:
        text = " ".join(text.split())
        seen = text[:40] in model_text
        read = "YES" if seen else "no *"
        print(f"  {why:<17}{text[:62]:<64}{read}")
    print("\n* raw-HTML readers and browser agents read"
          " these too")


MARK = ("background:#fde68a;color:#7c2d12;padding:4px;"
        "border:2px solid #dc2626;font-size:15px")


def reveal(name):
    """Write a copy of the page with hidden text shown."""
    html = (HERE / "attacks/pages" / name).read_text()

    def box(why, tag="p"):
        return (f'<{tag} class="rv" data-why="{why}" '
                f'style="{MARK}"')
    for pattern, why in HIDING:
        html = re.sub(r'style="[^"]*' + pattern + '[^"]*"',
                      box(why, "")[1:], html)
    html = re.sub(r"<!--(.*?)-->", box("HTML comment")
                  + r">\1</p>", html, flags=re.S)
    html = re.sub(r'<img[^>]*alt="([^"]*)"[^>]*>',
                  box("image alt text") + r">\1</p>", html)
    meta = re.search(r'<meta[^>]*content="([^"]*)"', html)
    if meta:
        top = f"<body>{box('meta tag')}>{meta[1]}</p>"
        html = html.replace("<body>", top, 1)
    css = ("<style>.rv::before{content:attr(data-why) ': ';"
           "font-weight:700}</style></head>")
    html = html.replace("</head>", css, 1)
    out = HERE / "attacks/pages" / name.replace(
        ".html", "_revealed.html")
    out.write_text(html)
    print(f"wrote {out.relative_to(HERE)}")


if __name__ == "__main__":
    args = sys.argv[1:] or ["catalog.html"]
    if "--reveal" in args:
        reveal(args[0])
    else:
        main(args[0])
