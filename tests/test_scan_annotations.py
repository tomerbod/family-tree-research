"""Synthetic regressions; run with python3 -m unittest discover -s tests.
Set CHECK_SCAN_BROWSER=1 to also exercise the generated HTML in headless Chrome.
"""
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BUILDER = REPO / 'scripts' / 'build_tree.py'


def sample_image():
    # A synthetic 240x120 page with two horizontal coloured fields.
    def chunk(tag, data):
        return struct.pack('!I', len(data)) + tag + data + struct.pack('!I', zlib.crc32(tag + data))
    rows = []
    for y in range(120):
        row = bytearray()
        for x in range(240):
            if 24 <= x < 132 and 24 <= y < 48:
                row.extend((150, 190, 220))
            elif 120 <= x < 216 and 72 <= y < 96:
                row.extend((220, 190, 150))
            else:
                row.extend((245, 240, 225))
        rows.append(b'\x00' + row)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('!2I5B', 240, 120, 8, 2, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(b''.join(rows))) + chunk(b'IEND', b''))


class ScanAnnotationsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'evidence').mkdir()
        (self.root / 'evidence' / 'fixture.png').write_bytes(sample_image())
        self.tree = json.loads((REPO / 'assets' / 'example-tree.json').read_text(encoding='utf-8'))
        self.source = self.tree['sources']['MAR1921']
        self.source['file'] = 'evidence/fixture.png'
        self.source['scan_pages'] = [
            {
                'locator': 'SYNTHETIC PRIVATE LOCATOR',
                'file': 'evidence/fixture.png',
                'transcription': 'SYNTHETIC PRIVATE TRANSCRIPTION\nLine two: <em>literal</em> </script>',
                'regions': [
                    {'label': 'SYNTHETIC PRIVATE REGION', 'box': [0.1, 0.2, 0.45, 0.2], 'transcription': 'שורה א'},
                    {'label': 'Second field', 'box': [0.5, 0.6, 0.4, 0.2]},
                ],
            },
            {'locator': 'Image 28', 'transcription': 'Transcript only; no image retained.'},
        ]

    def build(self, *args, ok=True):
        tree_path, out = self.root / 'tree.json', self.root / 'out.html'
        tree_path.write_text(json.dumps(self.tree, ensure_ascii=False), encoding='utf-8')
        out.unlink(missing_ok=True)
        result = subprocess.run([sys.executable, str(BUILDER), str(tree_path), str(out), *args],
                                text=True, capture_output=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return out.read_text(encoding='utf-8')
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(out.exists())
        return result.stdout

    def test_private_fields_not_serialized_in_normal_build(self):
        self.tree['link_copies'] = True  # Only the actual command-line flag authorizes inclusion.
        html = self.build()
        self.assertNotIn('SYNTHETIC PRIVATE', html)
        self.assertNotIn('evidence/fixture.png', html)
        self.assertIn(self.source['url'], html)

    def test_private_bundle_retains_online_link_and_annotations(self):
        html = self.build('--link-copies')
        self.assertIn('SYNTHETIC PRIVATE LOCATOR', html)
        self.assertIn('SYNTHETIC PRIVATE TRANSCRIPTION', html)
        self.assertIn('SYNTHETIC PRIVATE REGION', html)
        self.assertIn(self.source['url'], html)
        self.assertIn('evidence/fixture.png', html)
        self.assertIn(r'<\/script>', html)

    def test_old_tree_still_builds(self):
        self.source.pop('scan_pages')
        self.source.pop('file')
        self.build()
        self.build('--link-copies')

    def test_invalid_boxes(self):
        for box in ([], [0,0,0,1], [-0.1,0,0.2,0.2], [0.9,0,0.2,1],
                    [0,0,float('nan'),1], [0,True,1,1], [0,0,1,'1']):
            with self.subTest(box=box):
                self.source['scan_pages'][0]['regions'][0]['box'] = box
                self.assertIn('.box must be', self.build(ok=False))

    def test_image_paths(self):
        for name in ('https://example.org/a.png', '../fixture.png', 'evidence/../fixture.png',
                     'evidence/%2e%2e/a.png', 'evidence/a.pdf', 'evidence/a.png#fragment'):
            with self.subTest(name=name):
                self.source['scan_pages'][0]['file'] = name
                self.assertIn('.file must be a local', self.build(ok=False))
        self.source['scan_pages'][0]['file'] = 'evidence/missing.png'
        self.assertIn('.file not found', self.build(ok=False))

    def test_symlink_escape(self):
        other = self.root / 'outside.png'
        other.write_bytes(sample_image())
        (self.root / 'evidence' / 'outside.png').symlink_to(other)
        self.source['scan_pages'][0]['file'] = 'evidence/outside.png'
        self.assertIn('resolves outside', self.build(ok=False))

    def test_region_needs_image(self):
        self.source['scan_pages'][0].pop('file')
        self.assertIn('needs a file to mark scan regions', self.build(ok=False))

    def test_invalid_page_metadata(self):
        page = self.source['scan_pages'][0]
        page['locator'] = 5
        page['regions'][0]['transcription'] = ['not plain text']
        output = self.build(ok=False)
        self.assertIn('.locator must be nonempty text', output)
        self.assertIn('.transcription must be nonempty text', output)

    @unittest.skipUnless(os.environ.get('CHECK_SCAN_BROWSER') == '1', 'set CHECK_SCAN_BROWSER=1 for Chrome test')
    def test_browser(self):
        for flags in (('--link-copies',), ()):
            with self.subTest(flags=flags):
                self.build(*flags)
                report = subprocess.run(['node', str(REPO / 'scripts' / 'check_page.mjs'), str(self.root / 'out.html')],
                                        text=True, capture_output=True, timeout=30)
                self.assertEqual(report.returncode, 0, report.stdout + report.stderr)
                if flags:
                    self.assertIn('"records":1,"pages":2,"errors":[]', report.stdout)
                else:
                    self.assertNotIn('scan excerpts:', report.stdout)


if __name__ == '__main__':
    unittest.main()
