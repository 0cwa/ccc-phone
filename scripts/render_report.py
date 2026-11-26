"""Pure, offline HTML rendering for the repository's deliberately small Markdown subset.

Supports headings, paragraphs, single-line lists, simple pipe tables, inline code,
bold text and links. Unsupported constructs raise ValueError; this is not CommonMark.
"""

from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


TOKEN = re.compile(r"`([^`\n]+)`|\[([^\]\n]+)\]\(([^()\s]+)\)|\*\*([^*\n]+)\*\*")
BLOCK = re.compile(r"^(#{1,6} |\||- |\d+\. )")
UNSUPPORTED = re.compile(r"^(?:\s+\S|>|`{3}|~{3}|[*+] |\d+\) |\[[^]]+\]:|<|[-*_]{3,}\s*$)")


def _table(headers, rows):
    head = ''.join(f'<th scope="col">{cell}</th>' for cell in headers)
    body = ''.join('<tr>' + ''.join(f'<td>{cell}</td>' for cell in row) + '</tr>' for row in rows)
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def _markdown(text, inline):
    lines, output, toc, seen, i = text.splitlines(), [], [], set(), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if UNSUPPORTED.match(line):
            raise ValueError(f'Unsupported Markdown block at line {i + 1}: {line[:80]}')
        heading = re.fullmatch(r'(#{1,6}) (.+)', line)
        if heading:
            depth, title = len(heading[1]), heading[2]
            base = 'section-' + re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
            key, suffix = base, 2
            while key in seen:
                key, suffix = f'{base}-{suffix}', suffix + 1
            seen.add(key)
            if depth > 1:
                output.append(f'<h{depth} id="{key}">{inline(title)}</h{depth}>')
            if depth == 2:
                toc.append((key, title))
            i += 1
        elif line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                if not lines[i].endswith('|'):
                    raise ValueError(f'Table row must end with a pipe at line {i + 1}')
                rows.append([cell.strip() for cell in lines[i][1:-1].split('|')])
                i += 1
            if len(rows) < 2 or not all(re.fullmatch(r':?-{3,}:?', x) for x in rows[1]):
                raise ValueError('Table requires a header separator row')
            if any(len(row) != len(rows[0]) for row in rows):
                raise ValueError('Table column counts differ; escaped or embedded pipes are unsupported')
            output.append(_table([inline(x) for x in rows[0]], [[inline(x) for x in row] for row in rows[2:]]))
        elif re.match(r'^(- |\d+\. )', line):
            ordered = not line.startswith('- ')
            pattern = r'^\d+\. (.*)$' if ordered else r'^- (.*)$'
            start = int(line.split('.')[0]) if ordered else 1
            items = []
            while i < len(lines) and (match := re.fullmatch(pattern, lines[i])):
                items.append('<li>' + inline(match[1]) + '</li>')
                i += 1
            tag, attr = ('ol', f' start="{start}"') if ordered else ('ul', '')
            output.append(f'<{tag}{attr}>' + ''.join(items) + f'</{tag}>')
        else:
            paragraph = [line]
            i += 1
            while i < len(lines) and lines[i].strip() and not BLOCK.match(lines[i]):
                if UNSUPPORTED.match(lines[i]):
                    raise ValueError(f'Unsupported Markdown block at line {i + 1}: {lines[i][:80]}')
                paragraph.append(lines[i])
                i += 1
            output.append('<p>' + inline(' '.join(paragraph)) + '</p>')
    return '\n'.join(output), toc


class _Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.targets = [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a' and attrs.get('href', '').startswith('#'):
            self.targets.append(attrs['href'][1:])


def render_report(root: Path, stats: dict) -> str:
    """Return standalone HTML from canonical repository inputs; never write files."""
    root = Path(root)
    docs = {name: json.loads((root / 'data' / f'{name}.json').read_text(encoding='utf-8'))
            for name in ('sources', 'compatibility_seed', 'conflicts', 'open_questions')}
    snapshot = stats['as_of']
    if any(doc.get('as_of') != snapshot for doc in docs.values()):
        raise ValueError('Report data snapshot dates differ from build statistics')
    sources = docs['sources']['sources']
    by_id, by_label = {s['id']: s for s in sources}, {s['label']: s for s in sources}
    if len(by_id) != len(sources) or len(by_label) != len(sources):
        raise ValueError('Source IDs and display labels must be unique')

    def cite(source):
        return f'<a class="cite" href="#{escape(source["label"], quote=True)}" title="{escape(source["title"], quote=True)}">{escape(source["label"])}</a>'

    def refs(record):
        return ' '.join(cite(by_id[sid]) for sid in record['source_ids'])

    def plain(value):
        if re.search(r'`|\*\*|!\[|\]\(|~~|(?<!\w)(?:\*[^*]+\*|_[^_]+_)', value):
            raise ValueError(f'Unsupported or malformed inline Markdown: {value[:80]}')
        return escape(value)

    def inline(value):
        parts, end = [], 0
        for match in TOKEN.finditer(value):
            parts.append(plain(value[end:match.start()]))
            code, label, url, strong = match.groups()
            if code is not None:
                parts.append('<code>' + escape(code) + '</code>')
            elif strong is not None:
                parts.append('<strong>' + inline(strong) + '</strong>')
            else:
                if match.start() and value[match.start() - 1] == '!':
                    raise ValueError('Markdown images are unsupported')
                if urlsplit(url).scheme not in ('', 'http', 'https') or url.startswith('//'):
                    raise ValueError(f'Unsupported link URL: {url}')
                source = by_label.get(label)
                parts.append(cite(source) if source and source['url'] == url else
                             f'<a href="{escape(url, quote=True)}">{escape(label)}</a>')
            end = match.end()
        return ''.join(parts) + plain(value[end:])

    body, toc = _markdown((root / 'docs' / 'research.md').read_text(encoding='utf-8'), inline)
    appendices = [('compatibility-reports', 'Appendix A. Community compatibility reports'),
                  ('conflicts', 'Appendix B. Conflicts and scope traps'),
                  ('questions', 'Appendix C. Questions for operators'), ('sources', 'Appendix D. Source catalog')]
    def section(index):
        key, title = appendices[index]
        return f'<h2 id="{key}">{title}</h2>'

    body += section(0) + '<p>Selected community reports, not tests performed by this research. Missing firmware, hardware or individual test dates remain unknown. Read each configuration and qualification.</p>'
    rows = []
    for o in docs['compatibility_seed']['observations']:
        detail = ' / '.join(x for x in (o['firmware'], o['hardware_revision']) if x) or 'Not recorded'
        caveat = ' '.join(x for x in (o.get('caveat'), o.get('interpretation')) if x)
        cells = [o['vendor'] + ' ' + o['model'], detail] + [o[k] for k in ('registration', 'inbound', 'outbound', 'name', 'number', 'encryption', 'phonebook')]
        rows.append([escape(str(x)) for x in cells] + [escape(caveat) + '<br>' + escape(o['event_scope']) + '<br>' + refs(o)])
    body += _table(['Device', 'Firmware / hardware', 'Register', 'Incoming', 'Outgoing', 'Name', 'Number', 'Encryption', 'Phonebook', 'Scope / qualification / source'], rows) + section(1)
    for c in docs['conflicts']['conflicts']:
        statements = [str(v) for k, v in c.items() if k not in ('id', 'topic', 'resolution', 'source_ids')]
        body += '<section class="note"><h3>' + escape(c['topic']) + '</h3><ul>' + ''.join('<li>' + escape(x) + '</li>' for x in statements) + '</ul><p><strong>Handling:</strong> ' + escape(c['resolution']) + '</p><p>' + refs(c) + '</p></section>'
    body += section(2) + _table(['ID / role', 'Question', 'Sources'], [[escape(q['id'] + ' / ' + q['owner_role']), escape(q['question']), refs(q)] for q in docs['open_questions']['questions']])
    body += section(3) + '<p>URLs identify the originals. Retrieval dates are not deployment or handset-test dates. Source scope and reviewed-content notes describe the evidence actually examined.</p>'
    for s in sources:
        metadata = [s['source_type'], s['scope'], 'retrieved: ' + s['retrieved_at']]
        for key, label in [('source_date', s.get('source_date_kind', 'source date')), ('blob_sha', 'code blob'), ('content_reviewed', 'reviewed'), ('access_method', 'access')]:
            if s.get(key):
                metadata.append(label + ': ' + str(s[key]))
        body += '<section class="source" id="' + escape(s['label'], quote=True) + '"><h3><span>' + escape(s['label']) + '</span> ' + escape(s['title']) + '</h3><a href="' + escape(s['url'], quote=True) + '" rel="noreferrer">' + escape(s['url']) + '</a><p>' + escape(' · '.join(metadata)) + '</p></section>'
    nav = ''.join(f'<a href="#{key}">{escape(title)}</a>' for key, title in toc + appendices)
    metrics = ''.join(f'<div><strong>{int(stats[key])}</strong><span>{label}</span></div>' for key, label in [('sources', 'sources'), ('claims', 'attributed claims'), ('graph_nodes', 'graph nodes'), ('open_questions', 'operator questions')])
    css = (root / 'scripts' / 'report.css').read_text(encoding='utf-8')
    footer = 'Assisted by: ChatGPT. Public-source research; no live handset or network tests. See the <a href="../README.md">repository guide</a>, <a href="data-model.md">data model</a>, <a href="testing.md">test procedure</a> and <a href="../data/sources.json">source data</a>.'
    document = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CCC Telephony — Research and Knowledge Base</title><style>' + css + '</style></head><body><header class="hero"><div class="kicker">Chaos Communication Congress · Research snapshot · ' + escape(str(snapshot)) + '</div><h1>Connecting more phones to Congress</h1><p>Architecture, interoperability evidence and practical diagnostics for Eventphone, c3gsm and the surrounding telephone systems.</p><div class="metrics">' + metrics + '</div></header><div class="layout"><nav class="toc" aria-label="Report contents"><strong>Contents</strong>' + nav + '</nav><main>' + body + '<footer class="footer">' + footer + '</footer></main></div></body></html>'
    anchors = _Anchors()
    anchors.feed(document)
    if len(set(anchors.ids)) != len(anchors.ids) or set(anchors.targets) - set(anchors.ids):
        raise ValueError('Rendered report has duplicate IDs or unresolved internal links')
    return document
