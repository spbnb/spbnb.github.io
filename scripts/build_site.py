"""Regenerate the buildless GitHub Pages homepage from data/profile.json."""
from html import escape
from pathlib import Path
from datetime import date
from urllib.parse import quote
import json

ROOT = Path(__file__).resolve().parents[1]
profile = json.loads((ROOT / "data/profile.json").read_text(encoding="utf-8"))

def e(value):
    return escape(str(value), quote=True)

def authors_html(authors):
    return ", ".join(f"<strong>{e(a)}</strong>" if a.startswith("Peibo Sun") else e(a) for a in authors)

def paper_html(p):
    figure = (f'<div class="pub-figure"><img src="{quote(p["image"], safe="/")}" alt="{e(p["image_alt"])}" loading="lazy" decoding="async"></div>' if p["image"] else "")
    title = f'<a href="{e(p["url"])}">{e(p["title"])}</a>' if p["url"] else e(p["title"])
    link = f'<a class="pub-link" href="{e(p["url"])}">{e(p["link_label"])} <span aria-hidden="true">↗</span></a>' if p["url"] else ""
    if p.get("preprint_url"):
        link += f' <a class="pub-link" href="{e(p["preprint_url"])}">Preprint <span aria-hidden="true">↗</span></a>'
    venue = ", ".join(str(part) for part in (p["venue"], p["year"], p.get("citation_detail")) if part)
    return f'''<article class="publication{' no-image' if not figure else ''}" id="{e(p['id'])}" data-kind="{e(p['kind'])}">
      {figure}<div class="pub-content"><div class="pub-meta"><span class="venue-tag">{e(p['short_venue'])}</span><span class="status-tag">{e(p['status'])}</span></div>
      <h4 class="pub-title">{title}</h4><p class="pub-authors">{authors_html(p['authors'])}</p>
      <p class="pub-venue">{e(venue)}</p>{link}</div></article>'''

research = "".join(f'<article class="research-item"><h3>{e(r["title"])}</h3><p>{e(r["description"])}</p></article>' for r in profile["research"])
papers_by_id = {p["id"]: p for p in profile["publications"]}
def news_html(item):
    detail = e(item["text"])
    if item.get("paper"):
        detail += f' <a href="{e(papers_by_id[item["paper"]]["url"])}">Paper</a>'
    return f'<li><time datetime="{e(item["date"])}">{e(item["date"].replace("-", "."))}</time><p>{detail}</p></li>'

news = "".join(news_html(item) for item in profile["news"])
conference = "".join(paper_html(p) for p in profile["publications"] if p["kind"] == "conference")
journals = "".join(paper_html(p) for p in profile["publications"] if p["kind"] == "journal")
preprints = "".join(paper_html(p) for p in profile["publications"] if p["kind"] == "preprint")
counts = {kind: sum(p['kind'] == kind for p in profile['publications']) for kind in ['journal', 'conference', 'preprint']}
total = len(profile['publications'])
years = sorted({p['year'] for p in profile['publications']})
year_range = '–'.join(str(y) for y in sorted({years[0], years[-1]})) if years else ''
education = "".join(f'<article class="education-item"><img class="edu-logo" src="{e(d["logo"])}" alt="" width="52" height="52" loading="lazy"><div><h3>{e(d["school"])}</h3><p>{e(d["degree"])}</p>{"<p>" + e(d["department"]) + "</p>" if d["department"] else ""}</div><span class="education-date">{e(d["dates"])}</span></article>' for d in profile["education"])
awards = "".join(f'<li><span class="award-year">{e(a["year"])}</span><div><strong>{e(a["title"])}</strong>{"<span class=\"award-detail\"> · " + e(a["detail"]) + "</span>" if a["detail"] else ""}</div></li>' for a in profile["awards"])
structured = json.dumps({"@context":"https://schema.org", "@type":"Person", "name":profile["name"], "alternateName":profile["name_zh"], "url":profile["website"], "jobTitle":profile["role"], "affiliation":{"@type":"CollegeOrUniversity", "name":profile["university"]}, "email":profile["email"], "sameAs":[profile["github"], profile["researchgate"]]}, ensure_ascii=False)

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Peibo Sun (孙培博), Ph.D. student at Shanghai Jiao Tong University. Research in medical robotics, surgical sensing, image-guided intervention, and robot learning.">
  <meta name="theme-color" content="#fbfaf7">
  <meta property="og:title" content="Peibo Sun | Medical Robotics &amp; Robot Learning">
  <meta property="og:description" content="Research, publications, and academic CV. Ph.D. student at Shanghai Jiao Tong University.">
  <meta property="og:type" content="profile">
  <meta property="og:url" content="{profile['website']}">
  <meta property="og:image" content="{profile['website']}images/peibosun.jpeg">
  <link rel="canonical" href="{profile['website']}">
  <link rel="icon" href="images/icon.png">
  <link rel="stylesheet" href="css/site.css">
  <script src="js/site.js" defer></script>
  <script type="application/ld+json">{structured}</script>
  <title>Peibo Sun 孙培博 | Shanghai Jiao Tong University</title>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><nav class="wrap nav-inner" aria-label="Main navigation">
  <a class="wordmark" href="#main">Peibo Sun<span aria-hidden="true">.</span></a>
  <div class="nav-links"><a href="#research">Research</a><a href="#publications">Publications</a><a href="#education">Education</a><a href="#awards">Awards</a><a href="#cv">Curriculum vitae <span aria-hidden="true">↗</span></a></div>
</nav></header>
<main class="wrap" id="main">
  <section class="hero" aria-labelledby="name">
    <div class="hero-copy">
      <p class="eyebrow">Medical robotics &amp; robot learning</p>
      <h1 id="name">Peibo Sun <span class="name-zh" lang="zh-CN">孙培博</span></h1>
      <p class="role">Ph.D. Student</p>
      <p class="affiliation">School of Biomedical Engineering<br>Shanghai Jiao Tong University · IT3D</p>
      <p class="intro">I study sensing and learning for medical robotics, with a focus on force and tactile perception, image-guided intervention, and robust robot manipulation.</p>
      <div class="contact-links"><a class="button" href="#cv">Download CV <span aria-hidden="true">↓</span></a><a href="mailto:{profile['email']}">Email <span aria-hidden="true">↗</span></a><a href="{profile['github']}">GitHub <span aria-hidden="true">↗</span></a><a href="{profile['researchgate']}">ResearchGate <span aria-hidden="true">↗</span></a></div>
    </div>
    <figure class="portrait"><img src="images/peibosun.jpeg" alt="Portrait of Peibo Sun" width="218" height="254" fetchpriority="high"><figcaption>SHANGHAI JIAO TONG UNIVERSITY</figcaption></figure>
  </section>
  <section class="section" id="research" aria-labelledby="research-title">
    <div class="section-heading"><h2 id="research-title"><span class="section-number">01</span>Research interests</h2></div>
    <div class="research-grid">{research}</div>
  </section>
  <section class="section" id="news" aria-labelledby="news-title">
    <div class="section-heading"><h2 id="news-title"><span class="section-number">02</span>News</h2><p class="section-aside">Research milestones</p></div>
    <ul class="news-list">{news}</ul>
  </section>
  <section class="section" id="publications" aria-labelledby="publications-title">
    <div class="section-heading"><h2 id="publications-title"><span class="section-number">03</span>Publications</h2><p class="section-aside">{year_range}</p></div>
    <div class="filters" role="group" aria-label="Filter publications" hidden>
      <button class="filter" type="button" data-filter="all" aria-pressed="true">All works ({total})</button>
      <button class="filter" type="button" data-filter="journal" aria-pressed="false">Journal papers ({counts['journal']})</button>
      <button class="filter" type="button" data-filter="conference" aria-pressed="false">Conference papers ({counts['conference']})</button>
      <button class="filter" type="button" data-filter="preprint" aria-pressed="false">Preprints &amp; under review ({counts['preprint']})</button>
    </div>
    <p class="publication-count" aria-live="polite" aria-atomic="true">Showing {total} of {total} works</p>
    <div class="publication-group"><h3>Journal papers</h3>{journals}</div>
    <div class="publication-group"><h3>Conference papers</h3>{conference}</div>
    <div class="publication-group"><h3>Preprints &amp; manuscripts under review</h3>{preprints}</div>
    <p class="pub-footnote">* Equal contribution. † Corresponding author.</p>
  </section>
  <section class="section" id="education" aria-labelledby="education-title">
    <div class="section-heading"><h2 id="education-title"><span class="section-number">04</span>Education</h2></div>
    <div class="education-list">{education}</div>
  </section>
  <section class="section" id="awards" aria-labelledby="awards-title">
    <div class="section-heading"><h2 id="awards-title"><span class="section-number">05</span>Honors &amp; awards</h2></div>
    <ul class="awards-list">{awards}</ul>
  </section>
  <section class="section cv-section" id="cv" aria-labelledby="cv-title">
    <div class="section-heading"><h2 id="cv-title"><span class="section-number">06</span>Curriculum vitae</h2></div>
    <p class="cv-intro">Education, publications, research projects, and honors. Available in English and Chinese.</p>
    <div class="cv-options">
      <div class="cv-option"><h3>English</h3><div class="download-links"><a class="button outline" href="resources/Peibo_Sun_CV_EN.pdf" download>Download PDF <span aria-hidden="true">↓</span></a><a href="resources/Peibo_Sun_CV_EN.docx" download>Word (.docx)</a></div></div>
      <div class="cv-option" lang="zh-CN"><h3>中文简历</h3><div class="download-links"><a class="button outline" href="resources/Peibo_Sun_CV_ZH.pdf" download>下载 PDF <span aria-hidden="true">↓</span></a><a href="resources/Peibo_Sun_CV_ZH.docx" download>Word 可编辑版</a></div></div>
    </div>
  </section>
</main>
<footer class="wrap footer"><p>© {date.fromisoformat(profile['updated']).year} Peibo Sun · IEEE Student Member</p><p><a href="mailto:{profile['email']}">{profile['email']}</a> · Updated {date.fromisoformat(profile['updated']):%B %d, %Y}</p></footer>
</body>
</html>
'''
(ROOT / "index.html").write_text(html, encoding="utf-8", newline="\n")
print("Generated index.html from data/profile.json")
