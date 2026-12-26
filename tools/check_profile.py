"""Check the project index with Python, optionally verifying public sources via gh."""
import argparse
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit


def check(text, verify=False):
    links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', text)
    seen = set()
    sources = 0
    for title, url in links:
        parts = urlsplit(url)
        if parts.scheme != 'https' or not parts.hostname or parts.username or parts.query or url in seen:
            raise ValueError(f'Check link for {title}')
        seen.add(url)
        if parts.hostname != 'github.com':
            continue
        match = re.fullmatch(r'/dejoski/([\w.-]+)/blob/([\w.-]+)/([\w./-]+)', parts.path)
        if not match:
            raise ValueError(f'Expected a direct project code link for {title}')
        repo, branch, path = match.groups()
        sources += 1
        if verify:
            def api(endpoint):
                return json.loads(subprocess.check_output(['gh','api',f'repos/dejoski/{repo}{endpoint}']))
            if api('')['private'] or api(f'/contents/{path}?ref={branch}')['type'] != 'file':
                raise ValueError(f'Expected a public source file for {title}')
    if sources < 1:
        raise ValueError('Missing project index')
    return len(links), sources


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify-public', action='store_true', help='Check each code link via the GitHub CLI')
    args = parser.parse_args()
    text = (Path(__file__).resolve().parents[1] / 'README.md').read_text(encoding='utf8')
    print('Links and source files', check(text, args.verify_public))
