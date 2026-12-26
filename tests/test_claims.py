"""Exercise claims via the same build entry point as the skill (no real family data)."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / 'assets/test-claims.json').read_text())


class ClaimsTest(unittest.TestCase):
    def build(self, tree, expected_error=None):
        with tempfile.TemporaryDirectory() as tmp:
            source, page = Path(tmp) / 'tree.json', Path(tmp) / 'tree.html'
            source.write_text(json.dumps(tree))
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/build_tree.py'), str(source), str(page), '--plan'],
                                    capture_output=True, text=True)
            output = result.stdout + result.stderr
            if expected_error:
                self.assertNotEqual(result.returncode, 0, output)
                self.assertIn(expected_error, output)
                self.assertFalse(page.exists())
                self.assertNotIn('Traceback', output)
                return
            self.assertEqual(result.returncode, 0, output)
            data = page.read_text().split('var TREE = ', 1)[1]
            return json.JSONDecoder().raw_decode(data)[0], output

    def setUp(self):
        self.tree = copy.deepcopy(FIXTURE)
        self.claims = self.tree['people']['child']['claims']

    def test_separate_parent_edges_and_best_line(self):
        built, output = self.build(self.tree)
        self.assertEqual(built['people']['father']['status'], 'ok')
        self.assertEqual(built['people']['mother']['status'], 'lead')
        self.assertEqual(built['people']['mother']['own_status'], 'ok')
        self.assertEqual(built['people']['ancestor']['status'], 'ok')
        self.assertIn('check mother', output)
        self.assertNotIn('parent edges without', output)
        self.assertNotIn('source DEATH is never cited', output)

    def test_legacy_uncertain_link_is_fallback_only(self):
        self.tree['people']['child']['link'] = 'uncertain'
        del self.claims['maternal_link']
        built, _ = self.build(self.tree)
        self.assertEqual(built['people']['father']['status'], 'ok')
        self.assertEqual(built['people']['mother']['status'], 'strong')
        self.assertEqual(built['people']['ancestor']['status'], 'ok')

    def test_claim_privacy_warning(self):
        self.claims['identity']['locator'] = 'private@example.invalid'
        _, output = self.build(self.tree)
        self.assertIn('child.claims.identity may contain an email address', output)

    def test_repeated_url_is_not_independent(self):
        del self.tree['sources']['DEATH']['origin']
        self.tree['sources']['BURIAL']['url'] = self.tree['sources']['DEATH']['url']
        self.build(self.tree, 'Strong needs two independent records')

    def test_wrong_parent(self):
        self.claims['maternal_link']['parent'] = 'father'
        self.build(self.tree, 'parent must match mother ID')

    def test_duplicate_assessment(self):
        self.claims['duplicate'] = dict(self.claims['maternal_link'])
        self.build(self.tree, 'duplicate mother assessment')

    def test_unknown_key(self):
        self.claims['identity']['sources'] = ['NO_SUCH']
        self.build(self.tree, 'unknown source NO_SUCH')

    def test_compiled_tree_is_not_confirmation(self):
        self.tree['sources']['BIRTH']['kind'] = 'Compiled trees (leads only)'
        self.build(self.tree, 'Confirmed needs a non-compiled record')

    def test_copy_is_not_independent(self):
        self.tree['sources']['BURIAL']['origin'] = self.tree['sources']['DEATH']['origin']
        self.build(self.tree, 'Strong needs two independent records')

    def test_claims_do_not_publish_living_people(self):
        self.tree['people']['start']['claims'] = {'fact': {'type': 'identity', 'status': 'lead', 'text': 'Fictional memory', 'family': True}}
        self.build(self.tree, 'keep claims about living people in private research notes')

    def test_only_identity_can_replace_profile_citation(self):
        del self.claims['identity']
        self.build(self.tree, 'Confirmed) but cites no record')

    def test_malformed_claims(self):
        self.tree['people']['child']['claims'] = []
        self.build(self.tree, 'claims must be an object')

    def test_legacy_tree_does_not_require_claims(self):
        for name in ('example-tree.json', 'test-cousin-marriage.json'):
            with self.subTest(name=name):
                _, output = self.build(json.loads((ROOT / 'assets' / name).read_text()))
                self.assertNotIn('parent edges without', output)


if __name__ == '__main__':
    unittest.main()
