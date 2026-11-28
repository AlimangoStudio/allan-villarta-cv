"""Regenerate the portfolio grid in README.md from portfolio/videos.json.

usage: python tools/build_readme.py

Only the text between the GRID markers in README.md is replaced.
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
START, END = "<!-- GRID:START -->", "<!-- GRID:END -->"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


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
    out = [f"{n} published videos in {len(data['series'])} series. Each thumbnail links to the public post." + chr(10)]
    for s in data["series"]:
        vids = [v for v in data["videos"] if v["series"] == s["id"]]
        if not vids:
            continue
        out.append(f'### {s["title"]} ({len(vids)})\n')
        out.append(f'{s["blurb"]}\n')
        out.append(f'My role: {s["role"]}\n')
        out.append("<table>")
        for i in range(0, len(vids), 3):
            row = vids[i:i + 3]
            cells = "".join(cell(v) for v in row) + '<td width="33%"></td>' * (3 - len(row))
            out.append(f"<tr>{cells}</tr>")
        out.append("</table>\n")
    return "\n".join(out)


def main():
    data = json.loads((ROOT / "portfolio" / "videos.json").read_text(encoding="utf-8"))
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit("README.md has no GRID markers")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    total = len(data["videos"])
    new = f"{head}{START}\n{grid(data)}\n{END}{tail}"
    readme.write_text(new, encoding="utf-8", newline="\n")
    print(f"README grid rebuilt: {total} videos in {len(data['series'])} series")


if __name__ == "__main__":
    main()
