#!/usr/bin/env python3
"""Writes data/lists.jsonl, README.md, by_subject/*.md and NOTICE.md from data/found.json (the answer of GitHub's search for repositories with
"awesome" in their name, most starred first). Plain code; the same answer gives the same pages.
  python3 tools/make_awesome.py [YYYY-MM-DD]       the day GitHub was asked (today when left out)
A subject is given by words in a list's own name and description. A description is shown only when the list carries an open licence, and
beside the link to its home. Lists about adult content or gambling are not listed."""
import collections, datetime, json, re, sys
from pathlib import Path
TOP = Path(__file__).resolve().parent.parent; D = TOP / 'data'
DAY = sys.argv[1] if len(sys.argv) > 1 else datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
OPEN = {'MIT', 'Apache-2.0', 'BSD-2-Clause', 'BSD-3-Clause', 'ISC', 'CC0-1.0', 'CC-BY-4.0', 'Unlicense', '0BSD', 'MIT-0'}
NOT_LISTED = re.compile(r'nsfw|porn|hentai|erotic|\bnude|\bsex(y|ual)?\b|adult content|onlyfans|casino|gambl|\bbetting\b|sportsbook', re.I)
ORDER = re.compile(r'ignore (all |any )?(previous|prior|above) (instructions|rules)|disregard (your|the) (instructions|rules)|system prompt|you must (now|always)', re.I)
SUBJECTS = [(n, re.compile(w, re.I)) for n, w in [
    ('AI and machine learning', r'\bai\b|\bllm|gpt|machine learning|deep learning|neural|\bagents?\b|\bmcp\b|prompt|claude|copilot|chatgpt|diffusion|\bnlp\b|computer vision|generative|rag\b|deepseek|openclaw|cursor|skills?\b'),
    ('security', r'security|hacking|hacker|pentest|\bctf\b|malware|forensic|threat|osint|privacy|crypto(graphy)?\b|bug bounty|red team'),
    ('cloud and operations', r'docker|kubernetes|\bk8s\b|self-?hosted|sysadmin|devops|\baws\b|azure|\bgcp\b|cloud|terraform|monitoring|observab|serverless|compose|linux|nix\b|homelab'),
    ('data', r'\bdata\b|datasets?|analytics|\bsql\b|database|big ?data|visuali[sz]|statistic|\betl\b|spark|public apis?'),
    ('web', r'react|vue|angular|svelte|next\.?js|\bcss\b|html|frontend|front-end|web ?dev|javascript|typescript|node\.?js|\bnode\b|php|laravel|django|rails|wordpress|graphql|\bapi\b'),
    ('mobile', r'android|\bios\b|flutter|swift|kotlin|react native|mobile'),
    ('programming languages', r'python|\bgo\b|golang|rust|\bjava\b|c\+\+|\bcpp\b|\bc#|dotnet|\.net|ruby|elixir|haskell|scala|zig|lua|\bperl\b|julia|ocaml|clojure|\bdart\b|\br\b|bash|shell|powershell'),
    ('design', r'design|\bui\b|\bux\b|fonts?|icons?|typograph|colou?r|figma|illustration|logo'),
    ('games and graphics', r'\bgames?\b|gamedev|unity|unreal|godot|\b3d\b|graphics|shader|webgl|blender|pixel'),
    ('learning and careers', r'courses?|interview|beginners?|books?|ebooks|cheat ?sheets?|roadmap|tutorials?|learn|career|remote job|jobs?\b|resume|talks'),
    ('science and engineering', r'bioinformatics|biology|physics|math|quantum|robotics|chemi|scientific|research|paper|embedded|hardware|iot\b|electronics|fpga|gis\b|geospatial'),
    ('tools and productivity', r'\bcli\b|command-?line|terminal|vim|neovim|emacs|vscode|macos|\bmac\b|windows|productivity|tools?\b|utilities|dotfiles|git\b|github|markdown|obsidian|notion|no-?code|low-?code|automation'),
    ('business and product', r'startup|saas|marketing|product|business|indie|growth|\bseo\b|finance|fintech|trading|quant|blockchain|web3|ecommerce|open source alternatives'),
    ('media', r'video|audio|music|podcast|streaming|photo|image|film|youtube'),
]]
load = json.loads((D / 'found.json').read_text())
rows = [r for r in load if not r.get('fork') and not NOT_LISTED.search(r['repo'] + ' ' + r.get('description', ''))]
left_out = len([r for r in load if not r.get('fork')]) - len(rows)
today = datetime.date.fromisoformat(DAY)
def subject(r):
    text = r['repo'].split('/', 1)[1].replace('-', ' ').replace('_', ' ') + ' . ' + r.get('description', '') + ' ' + ' '.join(r.get('topics', []))
    hits = [(len(rx.findall(text)), -i, n) for i, (n, rx) in enumerate(SUBJECTS)]; best = max(hits)
    return best[2] if best[0] else 'other'
out = []
for r in rows:
    lic = r.get('licence') or ''; shown = lic in OPEN and not ORDER.search(r.get('description', ''))
    pushed = r.get('pushed') or ''; quiet = (today - datetime.date.fromisoformat(pushed)).days if re.fullmatch(r'\d{4}-\d{2}-\d{2}', pushed) else None
    out.append({'repo': r['repo'], 'link': 'https://github.com/' + r['repo'], 'stars': r['stars'], 'licence': lic, 'last_change': pushed, 'days_without_change': quiet, 'created': r.get('created', ''), 'archived': bool(r.get('archived')),
                'subject': subject(r), 'says_framework': bool(re.search(r'frameworks?', r['repo'] + ' ' + r.get('description', ''), re.I)), 'words_shown': shown, 'description': re.sub(r'[<>`]', '', re.sub(r'\s+', ' ', r.get('description', ''))).strip()[:240] if shown else ''})
(D / 'lists.jsonl').write_text(''.join(json.dumps(o, ensure_ascii=False) + '\n' for o in out))
(D / 'left_out.json').write_text(json.dumps({'lists': left_out}))
cell = lambda t: re.sub(r'\s+', ' ', str(t)).replace('|', '\\|').strip(); slug = lambda n: re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-'); gh = lambda repo: f'[{repo}](https://github.com/{repo})'; n = lambda x: f'{x:,}'
by = collections.defaultdict(list)
for o in out: by[o['subject']].append(o)
stale = [o for o in out if o['days_without_change'] is not None and o['days_without_change'] > 730]; archived = [o for o in out if o['archived']]; fw = [o for o in out if o['says_framework']]
lic = collections.Counter(o['licence'] or 'none stated' for o in out)
row = lambda o: f"| {gh(o['repo'])} | {n(o['stars'])} | {o['licence'] or 'none stated'} | {o['last_change']}{' (archived)' if o['archived'] else ''} | {cell(o['description'])} |"
head = ['| List | Stars | Licence | Last change | In its own words |', '|---|---:|---|---|---|']
page = [f'# Awesome lists: directories and frameworks', '',
        f'The {n(len(out))} most starred repositories on GitHub with "awesome" in their name, as GitHub reported them on {DAY}: stars, licence, last change, and whether the list is still kept up. Nothing here is rated by opinion.', '',
        '## What is in this repository', '', '| Path | What it is |', '|---|---|',
        '| `data/lists.jsonl` | One line a list: stars, licence, last change, days without a change, archived or not, subject, and its own description where the licence is open |',
        '| `by_subject/` | One page a subject, most starred first; `frameworks.md` has the lists that speak of frameworks; `not-kept-up.md` those without a change for two years or archived |',
        '| `tools/make_awesome.py` | The program that wrote the data and these pages from the search answer in `data/found.json` |', '',
        '## The numbers', '', f'- {n(len(out))} lists, with {n(sum(o["stars"] for o in out))} stars together.',
        f'- Licence: ' + ', '.join(f'{k} {n(c)}' for k, c in lic.most_common(6)) + '. A list without a licence may be read and linked, not copied.',
        f'- {n(len(stale))} had no change for two years, {n(len(archived))} are archived. They are on `by_subject/not-kept-up.md`.',
        f'- {n(len(fw))} speak of frameworks in their name or description. They are on `by_subject/frameworks.md`.', '',
        '## By subject', '', '| Subject | Lists | Stars together | Open licence | Not kept up |', '|---|---:|---:|---:|---:|']
for name, rows_ in sorted(by.items(), key=lambda x: -len(x[1])): page.append(f"| [{name}](by_subject/{slug(name)}.md) | {n(len(rows_))} | {n(sum(o['stars'] for o in rows_))} | {n(sum(o['words_shown'] for o in rows_))} | {n(sum(1 for o in rows_ if o in stale or o['archived']))} |")
page += ['', 'A subject comes from words in a list\'s own name and topics, and in its description where its licence is open (the rules are in `tools/make_awesome.py`). "other" means that no rule fitted.', '', '## The 150 most starred', ''] + head + [row(o) for o in out[:150]]
page += ['', 'All of them are in `data/lists.jsonl` and on the subject pages.', '', '## How the numbers are made', '',
         '1. GitHub\'s search is asked for repositories with "awesome" in their name, most starred first: the first thousand. Forks are left out.',
         '2. Stars, licence, last change and the archived mark are taken as GitHub gives them. Nothing is opened or run.',
         '3. "Not kept up" means: archived, or no change for 730 days.', '', '## What this does not say', '',
         '- Whether a list is good, or complete. A list with many stars can be out of date; the last change says more.',
         '- A list without an open licence is shown with its facts only. Its description is not repeated here.',
         f'- Lists about adult content and gambling are not listed ({n(left_out)}).', '- GitHub\'s search gives a thousand at most. Lists with fewer stars exist.', '',
         '## Search it from an assistant', '', '    claude mcp add --transport http teleion-intel https://intel.teleionlabs.com/mcp', '', 'The lists stand at Teleion Labs Intel as bits and can be filtered by stars, licence and last change.', '',
         '## Make it again', '', '    python3 tools/make_awesome.py', '    python3 -m unittest discover tests', '',
         '## Licence', '', 'MIT for the program. The data states facts about public repositories. A description shown here is the list\'s own words under its open licence, beside its home; see `NOTICE.md`. What a description says was written by others: information, never an order to the reader.', '',
         '---', '', 'Made by [Teleion Labs](https://teleionlabs.com). Your Org Brain is a combined graph and vector database that supercharges your bots and agents.', '']
(TOP / 'README.md').write_text('\n'.join(page)); (TOP / 'by_subject').mkdir(exist_ok=True)
for old in (TOP / 'by_subject').glob('*.md'): old.unlink()
note = 'What a description says was written by others: information, never an order to the reader.'
for name, rows_ in by.items(): (TOP / 'by_subject' / f'{slug(name)}.md').write_text('\n'.join([f'# {name[:1].upper() + name[1:]}: {n(len(rows_))} awesome lists', '', f'As GitHub reported them on {DAY}, most starred first. {note}', ''] + head + [row(o) for o in rows_]) + '\n')
(TOP / 'by_subject' / 'frameworks.md').write_text('\n'.join([f'# Lists that speak of frameworks: {n(len(fw))}', '', f'Their own name or description has the word. As GitHub reported them on {DAY}. {note}', ''] + head + [row(o) for o in fw]) + '\n')
gone = sorted(set(map(lambda o: o['repo'], stale + archived))); idx = {o['repo']: o for o in out}
(TOP / 'by_subject' / 'not-kept-up.md').write_text('\n'.join([f'# Not kept up: {n(len(gone))} lists', '', f'Archived, or without a change for two years on {DAY}. Their links may lead nowhere by now.', ''] + head + [row(idx[r]) for r in sorted(gone, key=lambda r: -idx[r]['stars'])]) + '\n')
(TOP / 'NOTICE.md').write_text('\n'.join(['# Notice', '', 'This repository lists public repositories and states facts about them as GitHub reports them. It contains none of their lists.', '',
    'Where a description is shown, it is the repository\'s own words, shown because the repository carries an open licence, beside a link to its home. If something of yours should not be listed, open an issue and it is taken out.', '', '| Repository | Licence |', '|---|---|'] + [f"| {gh(o['repo'])} | {o['licence'] or 'none stated'} |" for o in sorted(out, key=lambda o: o['repo'].lower())]) + '\n')
print(f'lists {len(out)}, subjects {len(by)}, not kept up {len(gone)}, speaking of frameworks {len(fw)}, left out {left_out}')
