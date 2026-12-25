"""Refresh public data only. Each source can fail independently."""
from collections import Counter
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen

from art import GOLD, MINT, label, svg

SITE = 'https://kodzero.dev'
START = '<!-- kodzero:start -->'
END = '<!-- kodzero:end -->'


def fetch(url, token=None):
    headers = {'User-Agent': 'KodZero-Profile'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    with urlopen(Request(url, headers=headers), timeout=20) as response:
        return response.read().decode()


def repositories():
    result = []
    for page in range(1, 101):
        url = f'https://api.github.com/users/Kamil-Krawiec/repos?type=owner&per_page=100&page={page}'
        batch = json.loads(fetch(url, os.getenv('GH_TOKEN')))
        result.extend(r for r in batch if not r['private'] and not r['fork'])
        if len(batch) < 100:
            if not result:
                raise ValueError('Empty repository list')
            return result
    raise ValueError('Incomplete pagination')


def dashboard(repos):
    counts = Counter(r['language'] for r in repos if r['language'])
    groups = sorted(counts.items(), key=lambda p: (-p[1], p[0]))
    if len(groups) > 4:
        groups = groups[:3] + [('Other', sum(n for _, n in groups[3:]))]
    if not groups:
        raise ValueError('No language data')
    stats = [('PUBLIC REPOS', len(repos)), ('STARS', sum(r['stargazers_count'] for r in repos)),
             ('FORKS', sum(r['forks_count'] for r in repos)), ('LANGUAGES', len(counts))]
    s = ''
    for i, (name, value) in enumerate(stats):
        x = 36 + i*246
        s += label(x, 65, value, 44) + label(x, 96, name, 18, MINT, True)
    x = 36
    for i, (name, count) in enumerate(groups):
        color = [MINT, GOLD, '#90aaff', '#e7a5ed'][i]
        width = 928 * count / sum(counts.values())
        s += f'<rect x="{x:.2f}" y="132" width="{width:.2f}" height="13" fill="{color}"/>'
        x += width
        s += label(36+i*246, 184, f'{name}  {count}', 19, color)
    s += label(36, 228, 'Primary language per repository  /  Excludes forks and unclassified code', 16, '#b7cfd5', True)
    return svg(1000, 256, s)


class Articles(HTMLParser):
    def __init__(self, section):
        super().__init__()
        self.pattern = re.compile('/' + section + '/[a-z0-9-]+/?')
        self.links = {}
        self.path = None

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.path = dict(attrs).get('href') or ''
            self.parts = []
            self.heading = []
            self.inside_heading = False
        elif self.path and tag in ('h2', 'h3'):
            self.inside_heading = True

    def handle_data(self, data):
        if self.path:
            self.parts.append(data)
            if self.inside_heading:
                self.heading.append(data)

    def handle_endtag(self, tag):
        if tag in ('h2', 'h3'):
            self.inside_heading = False
        if tag == 'a' and self.path:
            title = ' '.join(''.join(self.heading or self.parts).split())
            if self.pattern.fullmatch(self.path) and 0 < len(title) <= 160:
                self.links.setdefault(self.path, title)
            self.path = None


def latest(section):
    parser = Articles(section)
    parser.feed(fetch(f'{SITE}/{section}'))
    if not parser.links:
        raise ValueError(f'No entries in {section}')
    for path, title in list(parser.links.items())[:2]:
        safe = re.sub(r'([\\`*_[\]<>|~&!])', lambda m: f'&#{ord(m[0])};', title)
        yield f'- [{safe}]({SITE}{path})'


def update_readme(source):
    if source.count(START) != 1 or source.count(END) != 1:
        raise ValueError('Check README markers')
    before, after = source.split(START)
    _, tail = after.split(END)
    lines = [before + START, '**Videos**', '', *latest('yt'), '',
             '**Articles**', '', *latest('blog'), END + tail]
    return '\n'.join(lines)


if __name__ == '__main__':
    failed = False
    readme = Path('README.md')
    for file, render in [(Path('profile/github.svg'), lambda: dashboard(repositories())),
                         (readme, lambda: update_readme(readme.read_text()))]:
        try:
            file.write_text(render())
        except Exception as error:
            print(f'::warning::Keeping previous {file} ({type(error).__name__})')
            failed = True
    sys.exit(int(failed))
