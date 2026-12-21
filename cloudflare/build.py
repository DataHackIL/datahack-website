"""Assemble the self-hosted design and Cloudflare integration, entirely offline."""
import shutil
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "dist"
DONATE_LINK = '<a class="donate-link" href="/donate/">Donate</a>'


def add_donation_links(source):
    # Match the existing Contact item in the desktop and mobile menus so the
    # new item inherits the same structure and keyboard behavior.
    def add_menu_item(match):
        contact = match[0]
        donate = re.sub(r' (?:data-anchor|data-testid)="[^"]*"', '', contact)
        donate = donate.replace('href="/"', 'href="/donate/"').replace('>Contact<', '>Donate<')
        return contact + donate

    source, count = re.subn(
        r'<li\b[^>]*>(?:(?!</?li\b).)*data-anchor="anchors-miq6zem3"(?:(?!</?li\b).)*</li>',
        add_menu_item, source, flags=re.S,
    )
    if count != 3:
        raise ValueError("Expected three DataHack navigation menus")
    end = source.rindex("</footer>")
    return source[:end] + f'<div class="donate-footer">{DONATE_LINK}</div>' + source[end:]

if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(BASE / "design", OUT)
    for page, canonical in (("index.html", "/"), ("team.html", "/team")):
        path = OUT / page
        path.write_text(add_donation_links(path.read_text()).replace("</head>",
            f'<link rel="canonical" href="https://datahack.org.il{canonical}">'
            '<link rel="stylesheet" href="/assets/proportions.css"></head>'))
    (OUT / "assets").mkdir()
    for script in ("contact.js", "mirror.js", "proportions.css"):
        shutil.copyfile(BASE / "assets" / script, OUT / "assets" / script)
    shutil.copyfile(BASE.parent / "favicon.png", OUT / "assets/favicon.png")
    shutil.copyfile(BASE / "_headers", OUT / "_headers")
    (OUT / "404.html").write_text('<!doctype html><html lang="en"><title>Not found | DataHack</title><h1>Page not found</h1><a href="/">Back to DataHack</a></html>')
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n")
