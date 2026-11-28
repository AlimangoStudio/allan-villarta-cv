"""Regenerate the generated sections from the JSON data.

portfolio/videos.json   -> the video grid in README.md
portfolio/products.json -> the products and stack sections in README.md and index.html

usage: python tools/build_readme.py

Only the text between the START/END markers is replaced.
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NL = "\n"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def load(name):
    return json.loads((ROOT / "portfolio" / name).read_text(encoding="utf-8"))


def swap(text, name, body):
    a, b = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    if a not in text or b not in text:
        sys.exit(f"missing {name} markers")
    head, rest = text.split(a, 1)
    _, tail = rest.split(b, 1)
    return head + a + NL + body + NL + b + tail


def fmt(d):
    y, m, day = d.split("-")
    return f"{int(day)} {MONTHS[int(m) - 1]} {y}"


def cell(v):
    e = html.escape
    return (
        f'<td width="33%" valign="top">'
        f'<a href="{e(v["url"])}"><img src="portfolio/{e(v["thumb"])}" width="180" alt="{e(v["title"])}"></a><br>'
        f'<b>{e(v["title"])}</b><br>{e(v["note"])}<br>'
        f'<sub>{e(v["platform"])} · {fmt(v["date"])} · <a href="{e(v["url"])}">Watch</a></sub>'
        f"</td>"
    )


def grid(data):
    n = len(data["videos"])
    out = [f"{n} published videos in {len(data['series'])} series. Each thumbnail links to the public post." + NL]
    for s in data["series"]:
        vids = [v for v in data["videos"] if v["series"] == s["id"]]
        if not vids:
            continue
        out.append(f'### {s["title"]} ({len(vids)})' + NL)
        out.append(s["blurb"] + NL)
        out.append("My role: " + s["role"] + NL)
        out.append("<table>")
        for i in range(0, len(vids), 3):
            row = vids[i:i + 3]
            cells = "".join(cell(v) for v in row) + '<td width="33%"></td>' * (3 - len(row))
            out.append(f"<tr>{cells}</tr>")
        out.append("</table>" + NL)
    return NL.join(out)


def products_md(d):
    out = ["## Products and systems built in 2026" + NL, "My role on all of them: " + d["role"] + NL, d["note"] + NL]
    for g in d["groups"]:
        out.append(f"### {g['title']}" + NL)
        for i in g["items"]:
            name = f"[{i['name']}]({i['link']})" if i.get("link") else i["name"]
            out.append(f"- **{name}.** {i['text']} *{i['status']}. {i['repo']}. Stack: {i['stack']}.*")
        out.append("")
    return NL.join(out)


def stack_md(d):
    out = ["## Software and stack used" + NL]
    out += [f"- **{g['title']}:** " + ", ".join(g["items"]) for g in d["stack"]]
    return NL.join(out) + NL


def products_html(d):
    h = html.escape
    out = ["  <h2>Products and systems built in 2026</h2>",
           f'  <p class="note">{h(d["role"])} {h(d["note"])}</p>']
    for g in d["groups"]:
        out.append(f"  <h3>{h(g['title'])}</h3>")
        out.append('  <div class="services">')
        for i in g["items"]:
            nm = f'<a href="{h(i["link"])}">{h(i["name"])}</a>' if i.get("link") else h(i["name"])
            out.append(f'    <div><h4>{nm}</h4><p>{h(i["text"])}</p>'
                       f'<span class="meta"><b>{h(i["status"])}</b> · {h(i["repo"])}<br>Stack: {h(i["stack"])}</span></div>')
        out.append("  </div>")
    return NL.join(out)


def stack_html(d):
    h = html.escape
    out = ["    <h2>Software and stack used</h2>"]
    for g in d["stack"]:
        chips = "".join(f"<span>{h(x)}</span>" for x in g["items"])
        out.append(f'    <div class="stackgroup"><h5>{h(g["title"])}</h5><div class="chips">{chips}</div></div>')
    return NL.join(out)


def main():
    videos, prod = load("videos.json"), load("products.json")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = swap(text, "GRID", grid(videos))
    text = swap(text, "PRODUCTS", products_md(prod))
    text = swap(text, "STACK", stack_md(prod))
    readme.write_text(text, encoding="utf-8", newline=NL)
    cv = ROOT / "index.html"
    page = cv.read_text(encoding="utf-8")
    page = swap(page, "PRODUCTS", products_html(prod))
    page = swap(page, "STACK", stack_html(prod))
    cv.write_text(page, encoding="utf-8", newline="")
    print(f"built: {len(videos['videos'])} videos, {sum(len(g['items']) for g in prod['groups'])} products")


if __name__ == "__main__":
    main()
