"""Static copy of the Lyberosis Haravan store: every page plus its images, CSS and JS from hstatic.net.

    python3 mirror.py public

Pages keep their paths as .html files (/products/x -> products/x.html, /collections/x?page=2 -> x@page2.html,
with the page links rewritten to match), so any static host that serves /a from a.html works.
hstatic.net files are saved under /<host>/<path> and every reference to them is rewritten to the copy.
Cart, checkout, search and login need Haravan's server, so they do not work in the copy.
Re-run any time to refresh the copy.
"""
import os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote, urljoin, urlsplit

SITE = 'https://lyberosis.asia'
OUT = sys.argv[1]
LINK = re.compile(r'href="(?:https://lyberosis\.asia)?(/(?:(?:products|collections|pages|blogs)/[^"#?]*(?:\?page=\d+)?)?)"')
HOSTS = r'(?:theme|file|cdn|product)\.hstatic\.net'
ASSET = re.compile(r'(?:https?:)?//(' + HOSTS + r')(/[^"\'\s()<>\\]*[^"\'\s()<>\\/])')
PAGED = re.compile(r'href="(/[^"#?]*)\?page=(\d+)"')
CSS_URL = re.compile(r'url\(\s*[\'"]?(?!data:|//|https?:|/)([^\'")]+)')


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(rel, data):
    path = os.path.join(OUT, rel.lstrip('/'))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)


def file_of(host, path):
    return f'/{host}{unquote(path.split("?")[0])}'


def page_file(link):
    path, _, page = link.partition('?page=')
    return (path.rstrip('/') or '/index') + (f'@page{page}' if page else '') + '.html'


def main():
    pages, queue = {}, ['/', '/collections/all']
    while queue:
        link = queue.pop()
        if link in pages:
            continue
        try:
            pages[link] = get(SITE + link).decode('utf-8')
        except Exception as e:
            print('skip page', link, e)
            continue
        queue += [l for l in LINK.findall(pages[link]) if l not in pages]
    print(len(pages), 'pages')

    def fetch(u):
        try:
            data = get(f'https://{u[0]}{u[1]}')
        except Exception:
            return u, None
        save(file_of(*u), data)
        return u, data

    ok, texts, seen, todo = set(), {}, set(), list(pages.values())
    while todo:
        want = {u for t in todo for u in ASSET.findall(t)} - seen
        seen |= want
        todo = []
        with ThreadPoolExecutor(8) as ex:
            for u, data in ex.map(fetch, want):
                if data is None:
                    continue
                ok.add(u)
                if u[1].split('?')[0].endswith(('.css', '.js')):
                    t = texts[u] = data.decode('utf-8', 'replace')
                    base = f'https://{u[0]}{u[1]}'
                    # relative url(...) in CSS: fonts and background images next to the stylesheet
                    todo.append(t + ' '.join('//' + urlsplit(urljoin(base, r)).netloc + urlsplit(urljoin(base, r)).path + ' '
                                             for r in CSS_URL.findall(t)))
    print(len(ok), 'files from hstatic.net,', len(seen) - len(ok), 'failed')

    def local(m):
        return f'/{m[1]}{m[2]}' if (m[1], m[2]) in ok else m[0]

    for u, t in texts.items():
        save(file_of(*u), ASSET.sub(local, t).encode())
    for link, html in pages.items():
        html = ASSET.sub(local, html).replace('href="https://lyberosis.asia"', 'href="/"').replace('href="https://lyberosis.asia/', 'href="/')
        save(page_file(link), PAGED.sub(r'href="\1@page\2"', html).encode())
    save('/robots.txt', b'User-agent: *\nDisallow: /\n')


if __name__ == '__main__':
    main()
