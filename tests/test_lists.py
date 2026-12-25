import json, re, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parent.parent
OPEN = {'MIT', 'Apache-2.0', 'BSD-2-Clause', 'BSD-3-Clause', 'ISC', 'CC0-1.0', 'CC-BY-4.0', 'Unlicense', '0BSD', 'MIT-0'}
rows = [json.loads(l) for l in open(TOP / 'data' / 'lists.jsonl', encoding='utf-8') if l.strip()]

class Lists(unittest.TestCase):
    def test_every_list_has_its_facts_and_stands_once(self):
        self.assertGreater(len(rows), 500); self.assertEqual(len({r['repo'] for r in rows}), len(rows))
        for r in rows:
            self.assertEqual(r['link'], 'https://github.com/' + r['repo']); self.assertIn('awesome', r['repo'].lower()); self.assertIsInstance(r['stars'], int); self.assertIn('subject', r)
    def test_words_of_others_stand_only_under_an_open_licence(self):
        for r in rows:
            if r['description']: self.assertIn(r['licence'], OPEN, r['repo'])
            self.assertFalse(re.search(r'[<>`]', r['description']), r['repo'])
    def test_the_pages_and_the_program_carry_no_path_of_one_machine(self):
        for p in [TOP / 'README.md', TOP / 'NOTICE.md'] + list((TOP / 'tools').glob('*.py')): self.assertNotIn('/home/', p.read_text(encoding='utf-8'), p.name)
    def test_the_front_page_counts_what_the_data_holds(self):
        self.assertIn(f'The {len(rows):,} most starred repositories', (TOP / 'README.md').read_text(encoding='utf-8'))

if __name__ == '__main__': unittest.main()
