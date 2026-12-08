"""Search pages for Google.

The site itself opens every topic inside index.html (#synonyms), and Google ignores everything after #.
So each topic and each subject also gets a real page of its own, which Google can find and list:

  class-2/<topic-id>/index.html     one per topic, e.g. /class-2/synonyms/
  class-2/<subject>/index.html      maths, english, science (only subjects with topics)
  sitemap.xml, robots.txt           the list of pages Google should read

Each page is index.html with its own title, description and plain text about the topic (worksheet
titles, what the questions practise, the video), and <body data-topic="..."> so the normal app takes
over and shows the topic as usual. Run by `python3 tools/build.py check`, so the nightly worksheet
agent keeps these pages up to date. Do not edit the generated pages by hand.
"""
import html, json, re, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://' + (ROOT / 'CNAME').read_text().strip() + '/'
OUT = ROOT / 'class-2'
SUBJECT_INTRO = {
    'Maths': 'Free printable Class 2 (Grade 2) maths worksheets: numbers to 1000, place value, addition and subtraction with carrying and borrowing, multiplication tables, division, fractions, money, time, measurement, shapes and word problems.',
    'English': 'Free printable Class 2 (Grade 2) English grammar and writing worksheets: nouns, verbs, adjectives, pronouns, tenses, articles, prepositions, synonyms, opposites, punctuation, comprehension and paragraph writing.',
    'Science': 'Free printable Class 2 (Grade 2) science and EVS worksheets: plants, animals and their homes, the human body, food, water, air, weather, seasons, safety and our neighbourhood.',
}
e = lambda s: html.escape(str(s), quote=True)
START, END = '<!--static-->', '<!--/static-->'


def clip(s, n=158):
    s = re.sub(r'\s+', ' ', s).strip()
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0].rstrip(',;:') + '…'


def page(shell, *, title, desc, path, body_attr, main, ld, base=True):
    url = SITE + path
    h = shell
    if base:
        h = h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="/">', 1)
    h = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', h, count=1)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', h, count=1)
    h = re.sub(r'\n<link rel="canonical"[^>]*>|\n<meta property="og:[^>]*>|\n<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
    head = (f'\n<link rel="canonical" href="{url}">'
            f'\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="Life of P Worksheets">'
            f'\n<meta property="og:title" content="{e(title)}">\n<meta property="og:description" content="{e(desc)}">'
            f'\n<meta property="og:url" content="{url}">\n<meta property="og:image" content="{SITE}assets/icons/icon-512.png">'
            f'\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
    h = h.replace('</title>', '</title>' + head, 1)
    h = re.sub(r'<body[^>]*>', f'<body {body_attr}>' if body_attr else '<body>', h, count=1)
    h = re.sub(r'(<main id="app"[^>]*>).*?(</main>)', lambda m: m.group(1) + START + main + END + m.group(2), h, count=1, flags=re.S)
    return h


def crumbs(items):
    ld = {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + p} for i, (n, p) in enumerate(items)]}
    links = ' <span aria-hidden="true">/</span> '.join(
        f'<a href="{e(p) or "./"}">{e(n)}</a>' if i < len(items) - 1 else f'<b>{e(n)}</b>' for i, (n, p) in enumerate(items))
    return f'<nav class="crumbs" aria-label="Breadcrumb">{links}</nav>', ld


def what_they_practise(sheets):
    """The instructions children meet on these sheets, most common first, without repeats."""
    seen = {}
    for ws in sheets:
        for sec in ws.get('sections', []):
            t = re.sub(r'\s+', ' ', sec.get('title', '')).strip()
            if t and t.lower() not in seen:
                seen[t.lower()] = t
    return list(seen.values())[:12]


def topic_title(t):
    name = t['name']
    return f'{name} Worksheets for Class 2 (Grade 2) – Free Printable | Life of P'


def build(topics, index):
    shell = (ROOT / 'index.html').read_text()
    shell = re.sub(re.escape(START) + '.*?' + re.escape(END), '', shell, flags=re.S)
    by_topic = {}
    for s in index:
        by_topic.setdefault(s['topic'], []).append(s)
    subjects = [s for s in ('Maths', 'English', 'Science', 'Arabic', 'French') if any(t['subject'] == s for t in topics)]
    urls = ['']
    keep = set()

    for t in topics:
        tid, subj = t['id'], t['subject']
        listed = sorted(by_topic.get(tid, []), key=lambda x: x['number'])
        full_file = ROOT / 'data' / 'worksheets' / f'{tid}.json'
        full = json.loads(full_file.read_text()) if full_file.exists() else []
        n = len(listed)
        path = f'class-2/{tid}/'
        title = topic_title(t)
        desc = clip(f'Free printable {t["name"]} worksheets for Class 2 / Grade 2 (ICSE, CBSE): '
                    f'{n} sheet{"s" if n != 1 else ""} on {t["blurb"]}, with answer keys and a video lesson.')
        nav, bc = crumbs([('Class 2 worksheets', ''), (f'{subj} worksheets', f'class-2/{subj.lower()}/'), (t['name'], path)])
        practise = what_they_practise(full)
        related = [x for x in topics if x['subject'] == subj and x['id'] != tid]
        video = (f'<p><a href="{e(t["videoUrl"])}" target="_blank" rel="noopener">Watch the {e(t["name"])} video lesson on YouTube</a>, '
                 f'then print a worksheet to practise.</p>') if t.get('videoUrl') else ''
        main = f'''
<div class="seo">{nav}
<h1>{e(t["name"])} worksheets for Class 2</h1>
<p>{e(t.get("about") or t["blurb"])}</p>
<p>{n} free printable {e(subj.lower() if subj != "English" else subj)} worksheet{"s" if n != 1 else ""} for Class 2 (Grade 2, Standard 2), ICSE and CBSE: {e(t["blurb"])}. Each one fits on a single A4 page, has an answer key, and can also be done online.</p>
{video}
<h2>The worksheets</h2>
<ol>{"".join(f'<li><a href="{path}?sheet={e(s["id"])}">{e(s["title"])}</a> ({e(s["level"])})</li>' for s in listed)}</ol>
{('<h2>What children practise</h2><ul>' + ''.join(f'<li>{e(p)}</li>' for p in practise) + '</ul>') if practise else ''}
<h2>More Class 2 {e(subj)} worksheets</h2>
<ul>{"".join(f'<li><a href="class-2/{e(x["id"])}/">{e(x["name"])}</a></li>' for x in related)}</ul>
</div>'''
        ld = {'@context': 'https://schema.org', '@graph': [bc, {
            '@type': 'LearningResource', 'name': f'{t["name"]} worksheets for Class 2', 'description': desc,
            'url': SITE + path, 'learningResourceType': 'Worksheet', 'educationalLevel': 'Grade 2',
            'inLanguage': {'Arabic': 'ar', 'French': 'fr'}.get(subj, 'en'), 'isAccessibleForFree': True,
            'about': t['name'], 'teaches': t['blurb'],
            'audience': {'@type': 'EducationalAudience', 'educationalRole': 'student'},
            'publisher': {'@type': 'Organization', 'name': 'Life of P', 'url': SITE},
            'hasPart': [{'@type': 'LearningResource', 'name': s['title'], 'url': f'{SITE}{path}?sheet={s["id"]}'} for s in listed]}]}
        write(OUT / tid / 'index.html', page(shell, title=title, desc=desc, path=path, body_attr=f'data-topic="{e(tid)}"', main=main, ld=ld))
        keep.add(tid)
        urls.append(path)

    for subj in subjects:
        slug = subj.lower()
        path = f'class-2/{slug}/'
        ts = [t for t in topics if t['subject'] == subj]
        count = sum(len(by_topic.get(t['id'], [])) for t in ts)
        title = f'Class 2 {subj} Worksheets (Grade 2, ICSE & CBSE) – Free Printable | Life of P'
        desc = clip(f'{count} free printable Class 2 {subj} worksheets across {len(ts)} topics, each with a video lesson and answer key. ' + SUBJECT_INTRO.get(subj, ''))
        nav, bc = crumbs([('Class 2 worksheets', ''), (f'{subj} worksheets', path)])
        main = f'''
<div class="seo">{nav}
<h1>Class 2 {e(subj)} worksheets</h1>
<p>{e(SUBJECT_INTRO.get(subj, ""))} Every topic has a short video lesson on the Life of P YouTube channel, and each worksheet fits on one A4 page with an answer key.</p>
<ul>{"".join(f'<li><a href="class-2/{e(t["id"])}/">{e(t["name"])} worksheets</a>: {e(t["blurb"])} ({len(by_topic.get(t["id"], []))} sheets)</li>' for t in ts)}</ul>
</div>'''
        ld = {'@context': 'https://schema.org', '@graph': [bc, {
            '@type': 'CollectionPage', 'name': f'Class 2 {subj} worksheets', 'description': desc, 'url': SITE + path,
            'hasPart': [{'@type': 'LearningResource', 'name': f'{t["name"]} worksheets', 'url': f'{SITE}class-2/{t["id"]}/'} for t in ts]}]}
        write(OUT / slug / 'index.html', page(shell, title=title, desc=desc, path=path, body_attr=f'data-subject="{e(subj)}"', main=main, ld=ld))
        keep.add(slug)
        urls.insert(1, path)

    # pages for topics that no longer exist
    if OUT.exists():
        for d in OUT.iterdir():
            if d.is_dir() and d.name not in keep:
                for f in d.iterdir():
                    f.unlink()
                d.rmdir()

    # the home page: same plain-text list of subjects and topics, so Google can follow the links
    home_main = '\n<div class="seo"><h1>Class 2 worksheets for every Life of P video</h1>' \
        '<p>Free printable Standard 2 (Grade 2, ICSE and CBSE) worksheets for Maths, English and Science, each with a video lesson, an answer key and online practice.</p>' + \
        ''.join(f'<h2><a href="class-2/{s.lower()}/">Class 2 {e(s)} worksheets</a></h2><ul>' +
                ''.join(f'<li><a href="class-2/{e(t["id"])}/">{e(t["name"])}</a></li>' for t in topics if t['subject'] == s) + '</ul>'
                for s in subjects) + '</div>'
    home_ld = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Life of P Worksheets', 'alternateName': 'Life of P', 'url': SITE}
    home = page(shell, title='Class 2 Worksheets (Grade 2) – Free Printable Maths, English & Science | Life of P',
                desc=clip(f'{len(index)} free printable Class 2 / Grade 2 worksheets (ICSE, CBSE) for Maths, English and Science, '
                          'each with a video lesson, answer key and online practice.'),
                path='', body_attr='', main=home_main, ld=home_ld, base=False)
    (ROOT / 'index.html').write_text(home)

    today = datetime.date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f'  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>' for u in urls]
    sm.append('</urlset>')
    write(ROOT / 'sitemap.xml', '\n'.join(sm) + '\n')
    write(ROOT / 'robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')
    return len(urls)


def write(p, text):
    """Write only when the content changed, so the sitemap date is the only daily diff."""
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.name == 'sitemap.xml' and p.exists():
        strip = lambda s: re.sub(r'<lastmod>[^<]*</lastmod>', '', s)
        if strip(p.read_text()) == strip(text):
            return
    if not p.exists() or p.read_text() != text:
        p.write_text(text)
