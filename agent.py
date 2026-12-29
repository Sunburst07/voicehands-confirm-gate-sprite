#!/usr/bin/env python3
# VoiceHands Confirm-Gate: draft -> read back -> confirm/cancel -> execute.
# For people who cannot use their hands. Execution uses the Sprites GitHub
# connector gateway, so the GitHub token never enters this Sprite.
import json, os, sys, urllib.request, urllib.error
from pathlib import Path
PENDING = Path(__file__).with_name('pending.json')
REPO = os.environ.get('TARGET_REPO', 'Sunburst07/memory-agent')
LIST_URL = 'https://api.sprites.dev/v1/gateway/list'

def draft(instruction):
    title = instruction.strip().rstrip('.')
    if not title.lower().startswith('voicehands'):
        title = 'VoiceHands: ' + title
    body = ('Created by VoiceHands Confirm-Gate on the Fly.io Sprite '
            'voicehands-confirm-gate, after read-back and explicit confirm. '
            'Created via the Sprites GitHub connector gateway; the GitHub '
            'token never entered the Sprite. Instruction: ' + instruction)
    action = {'kind': 'create_github_issue', 'repo': REPO, 'title': title[:120], 'body': body}
    PENDING.write_text(json.dumps(action, indent=2))
    print('READ BACK (nothing sent yet):')
    print(' I will create a GitHub issue in ' + REPO)
    print(' Title: ' + action['title'])
    print(' Say CONFIRM to execute, or CANCEL to discard.')

def gateway_base():
    if os.environ.get('GITHUB_GATEWAY_BASE_URL'):
        return os.environ['GITHUB_GATEWAY_BASE_URL'].rstrip('/')
    with urllib.request.urlopen(LIST_URL, timeout=30) as r:
        data = json.load(r)
    found = []
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(v, str) and '/gateway/github/' in v:
                    found.append(v)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(data)
    if not found:
        raise SystemExit('No GitHub connector found: ' + json.dumps(data)[:400])
    return found[0].rstrip('/')

def confirm():
    if not PENDING.exists():
        raise SystemExit('No pending draft.')
    a = json.loads(PENDING.read_text())
    url = gateway_base() + '/repos/' + a['repo'] + '/issues'
    req = urllib.request.Request(url, data=json.dumps({'title': a['title'], 'body': a['body']}).encode(), headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            result = json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit('Gateway %s: %s' % (e.code, e.read().decode()[:400]))
    PENDING.unlink()
    print('CONFIRMED AND EXECUTED: ' + str(result.get('html_url', result)))

def cancel():
    PENDING.unlink(missing_ok=True)
    print('CANCELLED: draft discarded, nothing sent.')

def main():
    args = sys.argv[1:]
    if args[:1] == ['draft']:
        draft(' '.join(args[1:]))
    elif args[:1] == ['confirm']:
        confirm()
    elif args[:1] == ['cancel']:
        cancel()
    else:
        draft(input('Instruction: '))
        confirm() if input('Confirm or cancel? ').strip().lower().startswith('confirm') else cancel()

if __name__ == '__main__':
    main()
