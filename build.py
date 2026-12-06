#!/usr/bin/env python3
"""Build the static website from content/site.toml into _site/.

Standard library only (Python 3.11+). Usage: python3 build.py [--out _site]
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import shutil
import tomllib
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content" / "site.toml"
ASSETS = ROOT / "assets"

NAV = [
    ("research", "Research"),
    ("thesis-direction", "Thesis direction"),
    ("next-actions", "Next actions"),
    ("publications", "Publications"),
    ("thesis", "Licentiate thesis"),
    ("courses", "Courses"),
    ("study-planning", "Study planning"),
    ("links", "Links"),
]

STATUS_KEYS = {"preparation", "exploratory", "review", "published", "ongoing", "completed", "todo"}


def e(text: str) -> str:
    return html.escape(text, quote=True)


def fmt_date(value: str) -> str:
    """Format YYYY-MM-DD as '28 October 2026'; pass other values (e.g. a year) through."""
    try:
        d = dt.date.fromisoformat(value)
    except ValueError:
        return value
    return f"{d.day} {d.strftime('%B %Y')}"


def unknown(text: str = "To add") -> str:
    return f'<span class="unknown">{e(text)}</span>'


def value_or_unknown(value: str, text: str = "To add") -> str:
    return e(value) if value else unknown(text)


def hp(value: str) -> str:
    """Credits in Swedish higher education credits (1 hp = 1 ECTS credit)."""
    return f'{e(value)}&nbsp;<abbr title="higher education credits (1 hp = 1 ECTS credit)">hp</abbr>'


def status(key: str, label: str) -> str:
    if key not in STATUS_KEYS:
        raise ValueError(f"unknown status_key {key!r}; use one of {sorted(STATUS_KEYS)}")
    return f'<span class="status status-{key}">{e(label)}</span>'


def link(item: dict, base: str = "") -> str:
    url, label = item["url"], item["label"]
    external = urlparse(url).scheme in {"http", "https"}
    attrs = ' rel="noopener"' if external else ""
    if is_local_file(url):
        url = base + url
    out = f'<a href="{e(url)}"{attrs}>{e(label)}</a>'
    if item.get("access") == "sign-in":
        out += ' <span class="access">Sign-in may be required</span>'
    return out


def is_local_file(url: str) -> bool:
    """A path into assets/, such as "assets/docs/x.pdf"; the build prefixes the base path."""
    return url.startswith("assets/")


def link_list(items: list[dict], cls: str = "links", base: str = "") -> str:
    if not items:
        return ""
    lis = "".join(f"<li>{link(i, base)}</li>" for i in items)
    return f'<ul class="{cls}">{lis}</ul>'


def render_profile(c: dict, base: str) -> str:
    p = c["profile"]
    links = list(p["links"]) + [{"label": p["email"], "url": f"mailto:{p['email']}"}]
    photo = ""
    if p.get("photo"):
        photo = (
            f'<img class="portrait" src="{base}{e(p['photo'])}" alt="{e(p.get('photo_alt', ''))}"'
            ' width="480" height="480">'
        )
    video = render_video(p["video"], base) if p.get("video") else ""
    return f"""
<section class="profile{' has-video' if video else ''}" aria-labelledby="name">
  {photo}
  <div class="profile-text">
  <h1 id="name">{e(p['name'])}</h1>
  <p class="role">{e(p['role'])}<br>{e(p['affiliation'])}</p>
  <p class="lede">{e(p['focus'])}</p>
  {link_list(links, 'profile-links')}
  <p class="updated">Content status as of <time datetime="{e(c['site']['status_date'])}">{fmt_date(c['site']['status_date'])}</time></p>
  </div>
  {video}
</section>"""


def render_video(v: dict, base: str) -> str:
    captions = ""
    if v.get("captions"):
        captions = f'<track kind="captions" src="{base}{e(v["captions"])}" srclang="en" label="English">'
    transcript = ""
    if v.get("transcript"):
        transcript = f'<details><summary>Transcript</summary><p>{e(v["transcript"])}</p></details>'
    heading = v["title"] if v["title"][-1:] in "?!." else v["title"] + "."
    # preload="metadata", not "none": with "none", clicking the poster did not start the video in
    # Chrome (tested on 156), and the controls showed 0:00 instead of the length.
    return f"""
    <figure class="video">
      <video controls preload="metadata" playsinline poster="{base}{e(v['poster'])}" aria-label="{e(v['title'])}">
        <source src="{base}{e(v['src'])}" type="video/mp4">
        {captions}
        <a href="{base}{e(v['src'])}">Download the video (MP4)</a>
      </video>
      <figcaption><strong>{e(heading)}</strong> {e(v['caption'])}{transcript}</figcaption>
    </figure>"""


def to_confirm(items: list[str]) -> str:
    if not items:
        return ""
    lis = "".join(f"<li>{e(t)}</li>" for t in items)
    return f'<div class="to-confirm"><p class="small-heading">To confirm</p><ul>{lis}</ul></div>'


def paper_ref(c: dict, name: str) -> str:
    """A paper's name and status label, with the status taken from its entry on the page."""
    for r in c["research"]:
        if r["label"].startswith(name):
            return f"<cite>{e(name)}</cite> {status(r['status_key'], r['status_label'])}"
    if any(p["title"].startswith(name) for p in c["publications"]):
        return f"<cite>{e(name)}</cite> {status('published', 'Published')}"
    raise ValueError(f"[direction] names {name!r}, which matches no [[research]] or [[publications]] entry")


def render_direction(c: dict) -> str:
    d = c["direction"]
    kinds = "".join(f"""
    <article class="card">
      <h3>{e(k['title'])}</h3>
      <p>{e(k['text'])}</p>
      {f'<p class="paper">{paper_ref(c, k["paper"])} {e(k["paper_note"])}</p>' if k.get("paper") else ""}
    </article>""" for k in d["kinds"])
    return f"""
<section id="thesis-direction" class="direction" aria-labelledby="direction-h">
  <h2 id="direction-h">Thesis direction</h2>
  <p class="section-note">Working framing as of <time datetime="{e(d['as_of'])}">{fmt_date(d['as_of'])}</time>. {e(d['note'])}</p>
  <p>{e(d['questions'])}</p>
  <p>{e(d['hypothesis'])}</p>
  <div class="cards">{kinds}
  </div>
  <p>{e(d['further'])} {paper_ref(c, d['further_paper'])} {e(d['further_paper_note'])}</p>
  <p>{status(d['status_key'], d['status_label'])} {e(d['status_detail'])}</p>
  {to_confirm(d.get('to_confirm', []))}
</section>"""


def render_research(c: dict, base: str) -> str:
    cards = []
    for r in c["research"]:
        video = render_video(r["video"], base) if r.get("video") else ""
        summary = f"<p>{e(r['summary'])}</p>" if r.get("summary") else ""
        confirm = to_confirm(r.get("to_confirm", []))
        cards.append(f"""
  <article class="card{' card-wide' if video else ''}">
    <div class="card-head">
      <h3>{e(r['label'])}</h3>
      {status(r['status_key'], r['status_label'])}
    </div>
    <p class="meta">{e(r['label_note'])}</p>
    {f'<p class="authors">{e(r["authors"])}</p>' if r.get("authors") else ""}
    <p>{e(r['status_detail'])}</p>
    {summary}
    {video}
    {confirm}
    {link_list(r.get('links', []), base=base)}
  </article>""")
    date = fmt_date(c["site"]["status_date"])
    return f"""
<section id="research" aria-labelledby="research-h">
  <h2 id="research-h">Ongoing research</h2>
  <p class="section-note">Statuses as reported on {date}. Titles of unpublished work may change before submission.</p>
  <div class="cards">{''.join(cards)}
  </div>
</section>"""


def render_actions(c: dict) -> str:
    rows = []
    for a in c["actions"]:
        kind = a["kind"]
        if kind not in {"suggested", "confirmed"}:
            raise ValueError(f"action kind must be 'suggested' or 'confirmed', got {kind!r}")
        kind_html = f'<span class="kind kind-{kind}">{kind.capitalize()}</span>'
        date = (
            f'<time datetime="{e(a["target_date"])}">{fmt_date(a["target_date"])}</time>'
            if a.get("target_date")
            else unknown("Not set")
        )
        rows.append(f"""
      <tr>
        <th scope="row" data-label="Effort">{e(a['effort'])}</th>
        <td data-label="Next action">{e(a['next_action'])}</td>
        <td data-label="Type">{kind_html}</td>
        <td data-label="Target date">{date}</td>
      </tr>""")
    no_dates = "" if any(a.get("target_date") for a in c["actions"]) else " No target dates have been set yet."
    return f"""
<section id="next-actions" aria-labelledby="actions-h">
  <h2 id="actions-h">Next actions</h2>
  <p class="section-note"><strong>Suggested</strong> actions are planning prompts, not commitments. <strong>Confirmed</strong> actions have been agreed.{no_dates}</p>
  <div class="table-wrap">
  <table class="stack">
    <thead><tr><th scope="col">Effort</th><th scope="col">Next action</th><th scope="col">Type</th><th scope="col">Target date</th></tr></thead>
    <tbody>{''.join(rows)}
    </tbody>
  </table>
  </div>
</section>"""


def render_publications(c: dict) -> str:
    items = []
    for p in c["publications"]:
        items.append(f"""
  <li class="pub">
    <h3>{e(p['title'])}</h3>
    <p class="authors">{e(p['authors'])}</p>
    <p class="venue"><cite>{e(p['venue'])}</cite>, {e(p['details'])}, {e(p['year'])}.
      <span class="status status-published">Published</span> <span class="meta">{e(p['type'])}</span></p>
    <p>{e(p['summary'])}</p>
    {link_list(p.get('links', []))}
  </li>""")
    return f"""
<section id="publications" aria-labelledby="pubs-h">
  <h2 id="pubs-h">Publications</h2>
  <ol class="pubs" reversed>{''.join(items)}
  </ol>
</section>"""


def render_thesis(c: dict) -> str:
    t = c["thesis"]
    return f"""
<section id="thesis" aria-labelledby="thesis-h">
  <h2 id="thesis-h">Licentiate thesis</h2>
  <article class="pub">
    <h3>{e(t['title'])}</h3>
    <p class="authors">{e(t['author'])}</p>
    <p class="venue">{e(t['type'])}, {e(t['institution'])}, {e(t['year'])}.
      <span class="status status-published">Published</span></p>
    <p>{e(t['summary'])}</p>
    <p><strong>Supervisors:</strong> {e(t['supervisors'])}. <span class="meta">{e(t['supervisors_note'])}</span></p>
    {link_list(t.get('links', []))}
  </article>
</section>"""


def render_courses(c: dict, base: str) -> str:
    rows = []
    for k in c["courses"]:
        title = e(k["title"]) if k["title"] else f"Current LTU course {unknown('title to add')}"
        workspace = "".join(link(l, base) for l in k.get("links", []))
        ws_cell = (
            f'<td data-label="Workspace">{workspace}</td>' if workspace
            else '<td data-label="Workspace" class="empty"><span class="meta">—</span></td>'
        )
        # A planned course does not need its code yet, so an unknown one shows a dash, not "To add".
        code_cell = (
            '<td data-label="Code" class="empty"><span class="meta">—</span></td>'
            if k["status_key"] == "todo" and not k["code"]
            else f'<td data-label="Code">{value_or_unknown(k["code"])}</td>'
        )
        rows.append(f"""
      <tr>
        <th scope="row" data-label="Course">{title}</th>
        {code_cell}
        <td data-label="Credits">{hp(k['credits']) if k['credits'] else unknown()}</td>
        <td data-label="Status">{status(k['status_key'], k['status_label'])}</td>
        {ws_cell}
      </tr>""")
    notes = "".join(f"<li>{e(k['note'])}</li>" for k in c["courses"] if k.get("note"))
    s = c["study"]
    return f"""
<section id="courses" aria-labelledby="courses-h">
  <h2 id="courses-h">Courses</h2>
  <div class="table-wrap">
  <table class="stack">
    <thead><tr><th scope="col">Course</th><th scope="col">Code</th><th scope="col">Credits</th><th scope="col">Status</th><th scope="col">Workspace</th></tr></thead>
    <tbody>{''.join(rows)}
    </tbody>
  </table>
  </div>
  <ul class="notes">{notes}<li>Completed courses as recorded in {e(s['credits_source'])} on {fmt_date(s['credits_date'])}. {e(s['planned_note'])}</li></ul>
</section>"""


def check_credits(c: dict) -> None:
    """Fail the build if the Ladok figures and the course list disagree."""
    s = c["study"]
    completed = sum(float(k["credits"]) for k in c["courses"] if k["status_key"] == "completed")
    if abs(completed - float(s["course_credits"])) > 1e-9:
        raise ValueError(f"completed courses sum to {completed} hp but study.course_credits is {s['course_credits']}")
    if abs(float(s["thesis_credits"]) + completed - float(s["total_credits"])) > 1e-9:
        raise ValueError("study.thesis_credits + course credits != study.total_credits")


def render_study(c: dict) -> str:
    s = c["study"]
    rows = []
    for m in s["milestones"]:
        pending = m["state"].lower().startswith("to ")
        state = unknown(m["state"]) if pending else e(m["state"])
        date = e(fmt_date(m["date"])) if m["date"] else (unknown("Not set") if pending else '<span class="meta">—</span>')
        rows.append(f"""
      <tr>
        <th scope="row" data-label="Milestone">{e(m['milestone'])}</th>
        <td data-label="Status">{state}</td>
        <td data-label="Date">{date}</td>
      </tr>""")
    isp = link({"label": "Individual Study Plan (ISP)", "url": s["isp_url"], "access": "sign-in"})
    return f"""
<section id="study-planning" aria-labelledby="study-h">
  <h2 id="study-h">Study planning</h2>
  <dl class="facts">
    <div><dt>Programme</dt><dd>{e(s['programme'])} ({e(s['programme_code'])}), {hp(s['programme_credits'])}</dd></div>
    <div><dt>Credits recorded</dt><dd>{hp(s['total_credits'])}: thesis {hp(s['thesis_credits'])}, courses {hp(s['course_credits'])}</dd></div>
    <div><dt>Source</dt><dd>{e(s['credits_source'])}, {fmt_date(s['credits_date'])}</dd></div>
  </dl>
  <p>{isp}</p>
  <div class="table-wrap">
  <table class="stack">
    <thead><tr><th scope="col">Milestone</th><th scope="col">Status</th><th scope="col">Date</th></tr></thead>
    <tbody>{''.join(rows)}
    </tbody>
  </table>
  </div>
</section>"""


def render_links(c: dict) -> str:
    p = c["profile"]
    public = list(p["links"]) + [{"label": f"Email: {p['email']}", "url": f"mailto:{p['email']}"}]
    working = [l for r in c["research"] for l in r.get("links", []) if l.get("access") == "sign-in"]
    working += [l for k in c["courses"] for l in k.get("links", []) if not is_local_file(l["url"])]
    working.append({"label": "Individual Study Plan (ISP)", "url": c["study"]["isp_url"], "access": "sign-in"})
    return f"""
<section id="links" aria-labelledby="links-h">
  <h2 id="links-h">Links</h2>
  <div class="two-col">
    <div>
      <h3>Public</h3>
      {link_list(public, 'links vertical')}
    </div>
    <div>
      <h3>Working resources</h3>
      {link_list(working, 'links vertical')}
      <p class="meta">Overleaf, Canvas and ISP pages are private workspaces. They may require sign-in or project permission; listing them here does not grant access.</p>
    </div>
  </div>
</section>"""


def render_todo(c: dict) -> str:
    items = c.get("todo", {}).get("items", [])
    if not items:
        return ""
    lis = "".join(f"<li>{e(t)}</li>" for t in items)
    return f"""
<details class="todo">
  <summary>Details still to add ({len(items)})</summary>
  <ul>{lis}</ul>
</details>"""


def page(c: dict, body: str, base: str, title: str | None = None) -> str:
    s = c["site"]
    nav = "".join(f'<li><a href="{base}#{i}">{e(t)}</a></li>' for i, t in NAV)
    favicon = (
        "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
        "%3Crect width='32' height='32' rx='6' fill='%231f4e79'/%3E%3Ctext x='16' y='22' "
        "font-family='Georgia,serif' font-size='16' fill='white' text-anchor='middle'%3EAS%3C/text%3E%3C/svg%3E"
    )
    photo = c["profile"].get("photo")
    og_image = f'<meta property="og:image" content="{e(s["base_url"] + photo)}">' if photo else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title or s['title'])}</title>
<meta name="description" content="{e(s['description'])}">
<link rel="canonical" href="{e(s['base_url'])}">
<meta property="og:title" content="{e(s['title'])}">
<meta property="og:description" content="{e(s['description'])}">
<meta property="og:url" content="{e(s['base_url'])}">
<meta property="og:type" content="profile">
{og_image}
<link rel="icon" href="{favicon}">
<link rel="stylesheet" href="{base}assets/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{base}">{e(s['title'])}</a>
    <nav aria-label="Sections"><ul>{nav}</ul></nav>
  </div>
</header>
<main id="main" class="wrap" tabindex="-1">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p>Last updated <time datetime="{e(s['status_date'])}">{fmt_date(s['status_date'])}</time>.
    Source on <a href="https://github.com/adityasissodiya/adityasissodiya">GitHub</a>.</p>
  </div>
</footer>
</body>
</html>
"""


def build(out: Path) -> None:
    with CONTENT.open("rb") as f:
        c = tomllib.load(f)
    base = urlparse(c["site"]["base_url"]).path  # e.g. /adityasissodiya/
    if not base.endswith("/"):
        raise ValueError("site.base_url must end with '/'")

    check_credits(c)

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copytree(ASSETS, out / "assets")
    (out / ".nojekyll").write_text("")

    body = "".join([
        render_profile(c, base),
        render_research(c, base),
        render_direction(c),
        render_actions(c),
        render_publications(c),
        render_thesis(c),
        render_courses(c, base),
        render_study(c),
        render_links(c),
        render_todo(c),
    ])
    (out / "index.html").write_text(page(c, body, base), encoding="utf-8")

    not_found = f"""
<section class="profile">
  <h1>Page not found</h1>
  <p>This address does not exist. <a href="{base}">Go to the home page</a>.</p>
</section>"""
    (out / "404.html").write_text(page(c, not_found, base, "Page not found · " + c["site"]["title"]), encoding="utf-8")
    print(f"Built {out}/index.html for base path {base}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(ROOT / "_site"))
    build(Path(ap.parse_args().out))
