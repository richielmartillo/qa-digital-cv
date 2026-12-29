"""Compare every visible curriculum word, in order, against the downloadable PDF."""
from pathlib import Path
from html.parser import HTMLParser
import re
import unittest
import fitz

ROOT = Path(__file__).resolve().parents[1]

class CurriculumParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_main = False
        self.words = []
        self.ids = set()
        self.anchors = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'main': self.in_main = True
        if 'id' in attrs: self.ids.add(attrs['id'])
        if tag == 'a': self.anchors.append(attrs)

    def handle_endtag(self, tag):
        if tag == 'main': self.in_main = False

    def handle_data(self, data):
        if self.in_main: self.words.append(data)

def normalize(value):
    return re.sub(r'\s+', ' ', value.replace('\u200b', '').replace('●', ' ')).strip()

class UpdatedCurriculum(unittest.TestCase):
    def test_phone_removed_from_public_html_and_pdfs(self):
        html = (ROOT/'index.html').read_text(encoding='utf-8')
        self.assertNotIn('tel:', html)
        phone = r'44[\s()-]*9(?:[\s()-]*\d){8}'
        self.assertNotRegex(html, phone)
        for path in [*ROOT.glob('*.pdf'), *ROOT.glob('assets/cv/*.pdf')]:
            with self.subTest(pdf=path.name), fitz.open(path) as pdf:
                self.assertNotRegex(' '.join(page.get_text() for page in pdf), phone)
                for page in pdf:
                    self.assertFalse(any(link.get('uri', '').startswith('tel:') for link in page.get_links()))

    def test_complete_text_and_order_match_pdf(self):
        parser = CurriculumParser()
        parser.feed((ROOT/'index.html').read_text(encoding='utf-8'))
        with fitz.open(ROOT/'assets/cv/curriculo-richard-balestrim.pdf') as pdf:
            self.assertEqual(len(pdf), 2)
            expected = normalize(' '.join(page.get_text() for page in pdf))
        self.assertEqual(normalize(' '.join(parser.words)), expected)

    def test_navigation_and_download_resolve(self):
        parser = CurriculumParser()
        parser.feed((ROOT/'index.html').read_text(encoding='utf-8'))
        for anchor in parser.anchors:
            href = anchor.get('href', '')
            if href.startswith('#'): self.assertIn(href[1:], parser.ids)
            if 'download' in anchor:
                self.assertEqual(anchor['download'], 'Richard_Marlon_Balestrim_CV_PT.pdf')
                self.assertTrue((ROOT/href).read_bytes().startswith(b'%PDF-'))

if __name__ == '__main__': unittest.main()
