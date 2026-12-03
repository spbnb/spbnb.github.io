"""Regenerate index.html with the original homepage template and shared profile data."""
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SELECTED_IDS = ("checkvla", "mask-aware", "hollow-fbg", "spreg", "nosi", "retriever", "palpation")


def authors_html(authors):
    return ", ".join(
        f"<strong>{escape(author)}</strong>" if author.startswith("Peibo Sun") else escape(author)
        for author in authors
    )


def venue_html(paper):
    year = paper["year"] if paper["kind"] != "preprint" else None
    status = paper["status"] if paper["status"] != "Published" else None
    venue = ", ".join(str(part) for part in (paper["venue"], year, paper.get("citation_detail")) if part)
    return escape(" · ".join(part for part in (venue, paper.get("track"), status) if part))


def links_html(paper):
    links = []
    for url, label in ((paper["url"], paper.get("link_label", "Paper")), (paper.get("preprint_url"), "Preprint")):
        if url:
            links.append(f'<a href="{escape(url)}"><i class="fas fa-link" aria-hidden="true"></i> {escape(label)}</a>')
    return " ".join(links)


def paper_card(paper):
    image = ""
    if paper["image"]:
        image = (
            f'<div class="pub-img"><img src="{quote(paper["image"], safe="/")}" '
            f'alt="{escape(paper["image_alt"])}" loading="lazy"></div>'
        )
    title = escape(paper["title"])
    prefix, separator, remainder = title.partition(": ")
    if separator:
        title = f'<span class="pub-title-highlight">{prefix}:</span> <span class="pub-title-fade">{remainder}</span>'
    else:
        title = f'<span class="pub-title-fade">{title}</span>'
    badge = f'<span class="badge">{escape(paper["short_venue"])}</span>' if paper["kind"] != "preprint" else ""
    links = links_html(paper)
    rows = [f'                <div class="publication" id="{escape(paper["id"])}" data-kind="{escape(paper["kind"])}">']
    if image:
        rows.append(f"                    {image}")
    rows.append('                    <div class="pub-content">')
    if badge:
        rows.append(f"                        {badge}")
    rows.extend((
        f'                        <div class="pub-title">{title}</div>',
        f'                        <div class="pub-authors">{authors_html(paper["authors"])}</div>',
        f'                        <div class="pub-venue">{venue_html(paper)}</div>',
    ))
    if links:
        rows.append(f'                        <div class="pub-links">{links}</div>')
    rows.extend(("                    </div>", "                </div>"))
    return "\n".join(rows)


def compact_paper(paper):
    title = escape(paper["title"])
    if paper["url"]:
        title = f'<a href="{escape(paper["url"])}">{title}</a>'
    return f'''                    <li id="{escape(paper["id"])}" data-kind="{escape(paper["kind"])}">
                        <div class="other-pub-title">{title}</div>
                        <div class="other-pub-authors">{authors_html(paper["authors"])}</div>
                        <div class="other-pub-venue">{venue_html(paper)}</div>
                    </li>'''


def publications_html(papers, by_id):
    groups = ['                <h3 class="sub-section-title">Selected Publications</h3>']
    groups.extend(paper_card(by_id[paper_id]) for paper_id in SELECTED_IDS)
    groups.append('                <h3 class="sub-section-title">Other Publications</h3>')
    groups.append('                <ul class="other-pub-list">')
    groups.extend(compact_paper(paper) for paper in papers if paper["id"] not in SELECTED_IDS and paper["kind"] != "preprint")
    groups.append('                </ul>')
    groups.append('                <h3 class="sub-section-title">Preprints</h3>')
    groups.extend(paper_card(paper) for paper in papers if paper["kind"] == "preprint")
    groups.append('                <p class="pub-venue">* Equal contribution. † Corresponding author.</p>')
    return "\n".join(groups)


def news_html(item):
    detail = escape(item["text"])
    if item.get("paper"):
        detail += f' <a href="#{escape(item["paper"])}">Publication</a>'
    month = item["date"].replace("-", "/")
    return f'                    <li><time datetime="{escape(item["date"])}">[{escape(month)}]</time> {detail}</li>'


def award_html(award):
    detail = f', {escape(award["detail"])}' if award["detail"] else ""
    return f'                    <li><strong>{escape(award["title"])}</strong>{detail}, {escape(award["year"])}</li>'


def main():
    profile = json.loads((ROOT / "data/profile.json").read_text(encoding="utf-8"))
    papers = profile["publications"]
    by_id = {paper["id"]: paper for paper in papers}
    template = (ROOT / "templates/home.html").read_text(encoding="utf-8")
    values = {
        "PUBLICATIONS": publications_html(papers, by_id),
        "AWARDS": "\n".join(award_html(award) for award in profile["awards"]),
        "NEWS": "\n".join(news_html(item) for item in profile["news"]),
        "RESEARCHGATE": escape(profile["researchgate"]),
        "YEAR": str(date.fromisoformat(profile["updated"]).year),
    }
    homepage = re.sub(r"@@([A-Z]+)@@", lambda match: values[match.group(1)], template)
    (ROOT / "index.html").write_text(homepage, encoding="utf-8", newline="\n")
    print("Generated index.html from templates/home.html and data/profile.json")


if __name__ == "__main__":
    main()
