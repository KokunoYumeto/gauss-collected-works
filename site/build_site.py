"""Build the Gauss site (GitHub Pages, served from docs/) from what is already in this repository: README.md (the
original-language table, the authorship and sources section, kept word for word), the translation releases and original readers
(its reader PDFs), and site/scans.tsv (the scans the transcription follows). Rerun after every release or README change:
    python -I -B site/build_site.py [--fetch]   (needs the GitHub CLI `gh`, logged in, for the release list)
Writes docs/index.html. Every reader gets "Read online" (docs/read.html, a PDF.js viewer of the copy served by the site in docs/pdf/, so it never downloads)
and "Download" (the release asset). With --fetch (the Pages workflow, .github/workflows/pages.yml) the newest
PDFs are downloaded into docs/pdf/ at build time; docs/pdf/ is never committed, so the repository does not grow."""
import html, json, pathlib, re, shutil, subprocess, sys

SERVED = {}   # file name -> release asset URL, the PDFs the site serves under pdf/
RELDL = re.compile(r"https://github.com/KokunoYumeto/gauss-collected-works/releases/download/[^/\s\"]+/([^/\s\"]+\.pdf)")


def pair(url, label="Read online"):
    """'Read online' (the Pages copy) and 'Download' (the release asset) for one release PDF."""
    match = RELDL.fullmatch(url)
    if not match:
        raise ValueError(f"Unknown reader URL {url}")
    name = match.group(1)
    SERVED[name] = url
    return f'<a href="read.html?file={name}">{label}</a> · <a class="dl" href="{url}">Download</a>'

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "KokunoYumeto/gauss-collected-works"
readme = (ROOT / "README.md").read_text(encoding="utf-8")


def inline(md):
    """Markdown inline -> HTML: links, bold, italics; the text itself unchanged."""
    s = html.escape(md, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])", r"<em>\1</em>", s)
    s = s.replace('href="docs/', f'href="https://github.com/{REPO}/blob/main/docs/')
    s = re.sub(r'href="((?:original-language|translations)[^"]*)"', rf'href="https://github.com/{REPO}/tree/main/\1"', s)
    return s


def readers(cell_html):
    """Give local original readers and release assets the same controls."""
    def original(m):
        path = pathlib.PurePosixPath(m.group(1))
        if ".." in path.parts or path.suffix != ".pdf":
            raise ValueError(path)
        SERVED[path.name] = path
        return (f'<a href="read.html?file={path.name}">Read online</a> · '
                f'<a class="dl" href="https://github.com/{REPO}/raw/main/{path}">Download</a>')
    cell_html = re.sub(rf'<a href="(?:https://github.com/{REPO}/tree/main/)?(original-language/[^"]+\.pdf)">[^<]*</a>' , original, cell_html)
    return re.sub(r'<a href="(https://github.com/[^"]+/releases/download/[^"]+\.pdf)">[^<]*</a>',
                  lambda m: pair(m.group(1)), cell_html)


def section(title):
    m = re.search(r"^## " + re.escape(title) + r"\n(.*?)(?=^## |\Z)", readme, re.S | re.M)
    return m.group(1).strip() if m else ""


def table_rows(block):
    rows = [l for l in block.splitlines() if l.startswith("|")]
    return [[c.strip() for c in r.strip("|").split("|")] for r in rows[2:]]


orig = table_rows(section("Original-language editions"))
reading = {r[0]: r for r in table_rows(section("Reading editions"))}
authorship = [p.strip() for p in section("Authorship and sources").split("\n\n") if p.strip()]
intro = readme.split("\n## ")[0].split("\n", 1)[1].strip()

rel = json.loads(subprocess.run(["gh", "release", "list", "-R", REPO, "--limit", "50", "--json", "tagName,publishedAt"],
                                capture_output=True, text=True, encoding="utf-8").stdout)
# The newest edition that holds every book: tag gauss-YYYY-MM-DD, with a letter for a further release of the same day.
tag = max(r["tagName"] for r in rel if re.fullmatch(r"gauss-\d{4}-\d\d-\d\d[a-z]?", r["tagName"]) and r.get("publishedAt"))
info = subprocess.run(["gh", "release", "view", tag, "-R", REPO, "--json", "assets"],
                      capture_output=True, text=True, encoding="utf-8", check=True)
url = {a["name"]: a["url"] for a in json.loads(info.stdout)["assets"]}

VOLS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X.1", "X.2", "XI.1", "XI.2", "XII"]


def tr_link(vol, lang):
    v = vol.replace(".", "")
    for n in url:
        if re.fullmatch(rf"Gauss_Werke_{v}_{lang}(_Selection|_Auswahl)?\.pdf", n):
            first = f"Gauss_Werke_{v}_{lang}_First_Translation.pdf"
            more = f'<br><span class="small">First translation: {pair(url[first])}</span>' if first in url else ""
            return f'{"English" if lang == "English" else "Deutsch"}: {pair(url[n])}{more}'
    if lang == "Deutsch" and vol in {"X.2", "XI.2"}:
        return '<span class="none">Original in German</span>'
    raise ValueError(f"No {lang} reader for {vol}")


def reading_link(vol):
    """The reading edition: original, English and German in one PDF. Release files get both controls, others a plain link."""
    r = reading.get(vol)
    if not r:
        return "—"
    u = re.search(r"\]\(([^)\s]+)\)", r[3]).group(1)
    return f'{pair(u) if RELDL.fullmatch(u) else f"<a href={chr(34)}{u}{chr(34)}>Read online</a>"}<br><span class="small">{r[2]} pages</span>'


scans = {}
for line in (ROOT / "site" / "scans.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    v, ppn, pages = line.split("\t")
    scans[v] = (ppn, pages)

rows = []
by_vol = {r[0]: r for r in orig}
for v in VOLS:
    key = {"X.1": "X, part 1", "X.2": "X, part 2", "XI.1": "XI, part 1", "XI.2": "XI, part 2"}.get(v, v)
    r = by_vol.get(key)
    ppn, sp = scans.get(v, ("", ""))
    scan = f'<a href="https://gdz.sub.uni-goettingen.de/id/{ppn}">GDZ {ppn}</a><br><span class="small">{sp} scan pages</span>' if ppn else ""
    if r:
        rows.append(f"<tr><th>{v}</th><td>{inline(r[2])}</td><td>{reading_link(v)}</td><td>{readers(inline(r[3]))}{(' · ' + inline(r[4])) if len(r) > 4 and r[4] else ''}<br><span class='small'>{r[1]} pages</span></td>"
                    f"<td>{tr_link(v, 'English')}<br>{tr_link(v, 'Deutsch')}</td><td>{scan}</td></tr>")
    else:
        rows.append(f"<tr><th>{v}</th><td><span class='none'>not yet transcribed</span></td><td>—</td><td>—</td><td>—</td><td>{scan}</td></tr>")

coll = "<br>".join(f'{lab}: {pair(url[n])}' for n, lab in (("Gauss_Collected_English.pdf", "English, all fourteen books"),
                                                                ("Gauss_Werke_Deutsch.pdf", "Modern German, twelve books")) if n in url)
page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gauss, Werke: editions and translations</title>
<style>
:root{{--bg:#fdfcf8;--fg:#1f1d1a;--mute:#6b665d;--line:#ddd8cc;--link:#1d4f91}}
@media (prefers-color-scheme:dark){{:root{{--bg:#16150f;--fg:#ece8de;--mute:#a39d90;--line:#3a372f;--link:#8fb6ee}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 Georgia,"Times New Roman",serif}}
main{{max-width:980px;margin:0 auto;padding:24px 16px 48px}}
h1{{font-size:1.7rem;margin:.2em 0}} h2{{font-size:1.2rem;margin-top:2em;border-bottom:1px solid var(--line)}}
a{{color:var(--link)}} .small{{font-size:.85em;color:var(--mute)}} .none{{color:var(--mute)}}
.wrap{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:.92rem}}
th,td{{border-bottom:1px solid var(--line);padding:8px 6px;vertical-align:top;text-align:left}}
thead th{{font-size:.85rem;color:var(--mute)}}
@media (max-width:640px){{thead{{display:none}} table,tbody,tr,td,th{{display:block;width:auto}}
 tr{{border:1px solid var(--line);border-radius:6px;margin:0 0 12px;padding:6px 8px}} td,th{{border:0;padding:4px 0}}
 td:nth-of-type(1):before{{content:"Coverage: ";color:var(--mute)}} td:nth-of-type(2):before{{content:"Reading edition: ";color:var(--mute)}}
 td:nth-of-type(3):before{{content:"Original: ";color:var(--mute)}} td:nth-of-type(4):before{{content:"Translations: ";color:var(--mute)}} td:nth-of-type(5):before{{content:"Scan: ";color:var(--mute)}}}}
</style></head><body><main>
<h1>Carl Friedrich Gauss, <em>Werke</em></h1>
<p>{inline(intro.splitlines()[0].split("[Read online]")[0])}</p>
<p><strong>The whole <em>Werke</em> in one PDF</strong><br> {coll}</p>
<h2>Volumes</h2>
<p class="small">Reading edition: the original, the English translation and, except in X.2 and XI.2, the modern German one in one PDF,
linked passage by passage. Original language and translations: the full archive, each language in a PDF of its own, from the
<a href="https://github.com/{REPO}/releases/tag/{tag}">newest edition</a>.
The scans come from the
Göttingen State and University Library (GDZ) digitization of the volume.</p>
<div class="wrap"><table><thead><tr><th>Vol.</th><th>Coverage</th><th>Reading edition</th><th>Original language</th><th>Translations</th><th>Scan</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div>
<h2>Sources and editions</h2>
<p>All sources are in the repository: <a href="https://github.com/{REPO}/tree/main/original-language">original-language
sources</a>, <a href="https://github.com/{REPO}/tree/main/translations">English and German sources</a>, and the
<a href="https://github.com/{REPO}/blob/main/docs/english-german.md">translation guide</a>. All releases:
<a href="https://github.com/{REPO}/releases">github.com/{REPO}/releases</a>.</p>
<p><a href="https://github.com/{REPO}#rights">Rights and conditions of use</a> · <a href="https://github.com/{REPO}#reading-editions">Reading editions, also on Hexagon</a></p>\n<h2>Authorship and sources</h2>
{chr(10).join(f"<p>{inline(p)}</p>" for p in authorship)}
<p class="small">Read the <a href="https://github.com/{REPO}/blob/main/docs/original-language.md">source notes</a> for the scope of each selection and the readings in damaged copies.</p>
</main></body></html>
"""
(ROOT / "docs").mkdir(exist_ok=True)
if "--fetch" in sys.argv:   # the Pages workflow: the newest PDFs into docs/pdf/
    out = ROOT / "docs" / "pdf"; out.mkdir(exist_ok=True)
    for name, u in sorted(SERVED.items()):
        if isinstance(u, pathlib.PurePosixPath):
            shutil.copyfile(ROOT / u, out / name)
            continue
        tag = u.split("/download/")[1].split("/")[0]
        r = subprocess.run(["gh", "release", "download", tag, "-R", REPO, "-p", name, "-D", str(out), "--clobber"])
        if r.returncode != 0: sys.exit(f"download failed: {name}")
    print(len(SERVED), "PDFs in docs/pdf,", round(sum(f.stat().st_size for f in out.iterdir()) / 1e6, 1), "MB")
(ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")
print("docs/index.html", len(page), "bytes;", len(rows), "volumes; release", tag)
