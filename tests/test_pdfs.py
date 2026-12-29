"""Structural and full-text checks supplement mandatory visual review.
Run: python -m unittest discover -s tests -p 'test_*.py'
Dependencies: pypdf, pymupdf.
"""
import hashlib
import html
import json
from pathlib import Path
import re
import unittest
import fitz
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
DATA={lang:json.loads((ROOT/f'locales/{lang}.json').read_text(encoding='utf-8')) for lang in ['pt-BR','es-AR','en']}

def normalize(value):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', value))).strip()

def strings(value):
    if isinstance(value,str): yield value
    elif isinstance(value,list):
        for child in value: yield from strings(child)
    elif isinstance(value,dict):
        for child in value.values(): yield from strings(child)

class Documents(unittest.TestCase):
    def path(self,suffix):return ROOT/f'assets/cv/Richard_Marlon_Balestrim_CV_{suffix}.pdf'
    def test_all_public_pdfs_have_no_private_contacts(self):
        for path in [*ROOT.glob('*.pdf'), *ROOT.glob('assets/cv/*.pdf')]:
            with self.subTest(path=path.name), fitz.open(path) as doc:
                payload=' '.join(p.get_text() for p in doc)+str(doc.metadata)+doc.get_xml_metadata()+str([link for p in doc for link in p.get_links()])+str([annotation.info for p in doc for annotation in p.annots()])
                self.assertEqual(doc.embfile_count(),0)
                self.assertNotRegex(payload,r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|mailto:|tel:|44[\s()-]*9(?:[\s()-]*\d){8}')
    def test_portuguese_unchanged(self):
        original=(ROOT/'assets/cv/curriculo-richard-balestrim.pdf').read_bytes()
        self.assertEqual(hashlib.sha256(original).hexdigest(),'f02b5c439da5ff5bbb81edccd2eac66d6239d254f8a5aea08804228d5f076f0e')
        self.assertEqual(self.path('PT').read_bytes(),original)
        with fitz.open(self.path('PT')) as doc:
            text=normalize(' '.join(p.get_text() for p in doc))
            for marker in ['OBJETIVO PROFISSIONAL','RESUMO DE QUALIFICAÇÕES','junho/2026','Português: fluente']:self.assertIn(marker,text)
    def test_three_valid_two_page_a4_documents(self):
        for suffix in ['PT','ES','EN']:
            with self.subTest(suffix=suffix):
                path=self.path(suffix)
                self.assertEqual(path.read_bytes()[:5],b'%PDF-')
                self.assertTrue(path.read_bytes().rstrip().endswith(b'%%EOF'))
                reader=PdfReader(path,strict=True)
                self.assertEqual(len(reader.pages),2)
                self.assertFalse(reader.is_encrypted)
                for page in reader.pages:
                    self.assertAlmostEqual(float(page.mediabox.width),595.2756,delta=1)
                    self.assertAlmostEqual(float(page.mediabox.height),841.8898,delta=1)
                    self.assertGreater(len(page.extract_text()),1000)
                doc=fitz.open(path)
                self.assertFalse(doc.is_repaired)
                for page in doc:
                    self.assertGreater(len(page.get_pixmap().samples),10000)
    def test_every_translated_content_item_is_present(self):
        for lang,suffix in [('es-AR','ES'),('en','EN')]:
            with self.subTest(lang=lang):
                reader=PdfReader(self.path(suffix),strict=True)
                text=normalize(' '.join(p.extract_text() for p in reader.pages))
                from html.parser import HTMLParser
                class Visible(HTMLParser):
                    def __init__(self):super().__init__();self.active=False;self.keys=[]
                    def handle_starttag(self,tag,attrs):
                        attrs=dict(attrs)
                        if tag=='main':self.active=True
                        if self.active:self.keys.extend(attrs.get('data-i18n','').split())
                    def handle_endtag(self,tag):
                        if tag=='main':self.active=False
                visible=Visible();visible.feed((ROOT/'index.html').read_text(encoding='utf-8'))
                for key in visible.keys:self.assertIn(normalize(DATA[lang][key]),text,key)
                self.assertNotIn('\ufffd',text)
                self.assertEqual(reader.trailer['/Root']['/Lang'],lang)
    def test_contacts_names_technologies_and_links(self):
        for suffix in ['PT','ES','EN']:
            with self.subTest(suffix=suffix):
                doc=fitz.open(self.path(suffix));text=normalize(' '.join(p.get_text() for p in doc))
                for term in ['Richard Marlon Balestrim','Escuela de Educación Secundaria N° 13','Hub de Leitura','Cypress','Cucumber','Appium','Postman','WebdriverIO','Charles Proxy','Jenkinsfile','Python','MongoDB','TypeScript','2026','2022','2025','2009']:
                    self.assertIn(term,text)
                self.assertNotRegex(text,r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}')
                self.assertNotRegex(text,r'44[\s()-]*9(?:[\s()-]*\d){8}')
                links=[l['uri'].replace('http:','https:') for p in doc for l in p.get_links() if 'uri' in l]
                for url in ['https://www.linkedin.com/in/richard-marlon-balestrim','https://richielmartillo.github.io/qa-portfolio/','https://github.com/richielmartillo/testes-e2e-cypress','https://github.com/richielmartillo/hub-de-leitura-testes-api-postman','https://github.com/richielmartillo/exercicio-js']:
                    self.assertIn(url,links)
    def test_page_organization_fonts_and_text_bounds(self):
        for lang,suffix in [('es-AR','ES'),('en','EN')]:
            doc=fitz.open(self.path(suffix));d=DATA[lang]
            for key in ['current022','current023','current024','current025']:
                self.assertIn(d[key],doc[0].get_text())
            for key in ['current026','current027','current028','current047']:
                self.assertIn(d[key],doc[1].get_text())
            for page in doc:
                for font in page.get_fonts():
                    self.assertIn('Arial',font[3],font)
                    if font[1] not in ('n/a',''):self.assertGreater(len(doc.extract_font(font[0])[3]),0)
                for x0,y0,x1,y1,text,*_ in page.get_text('blocks'):
                    self.assertTrue(x0>=40 and x1<=556 and y0>=30 and y1<=822,(suffix,text))

    def test_ebac_geometry_matches_portuguese_reference(self):
        reference=fitz.open(self.path('PT'))
        def bars(page):
            return [drawing['rect'] for drawing in page.get_drawings()
                    if drawing.get('fill') and all(abs(c-.8745)<.002 for c in drawing['fill'])]
        for suffix in ['ES','EN']:
            with self.subTest(suffix=suffix), fitz.open(self.path(suffix)) as doc:
                for index,page in enumerate(doc):
                    self.assertEqual(page.rect,reference[index].rect)
                    expected,actual=bars(reference[index]),bars(page)
                    self.assertEqual(len(actual),len(expected))
                    for a,b in zip(actual,expected):
                        for coordinate,target in zip(a,b):self.assertAlmostEqual(coordinate,target,delta=.1)
                        # Rendered geometry as well as PDF vector coordinates, at 144 dpi.
                        pix=page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
                        self.assertTrue(all(abs(v-223)<=1 for v in pix.pixel(1100,round((a.y0+5)*2))))
                    spans=[span for block in page.get_text('dict')['blocks'] for line in block.get('lines',[]) for span in line['spans'] if span['text'].strip()]
                    for span in spans:
                        allowed=[9,10,16,20] if index==0 else [10]
                        self.assertTrue(any(abs(span['size']-size)<.02 for size in allowed),span)
                    for i,a in enumerate(spans):
                        for b in spans[i+1:]:
                            overlap=fitz.Rect(a['bbox']) & fitz.Rect(b['bbox'])
                            self.assertFalse(overlap.width>1 and overlap.height>3,(suffix,index,a['text'],b['text']))
                name=doc[0].search_for('Richard Marlon Balestrim')[0]
                original=reference[0].search_for('Richard Marlon Balestrim')[0]
                self.assertAlmostEqual(name.x0,original.x0,delta=.5)
                # Font editions may report different ascent boxes; compare baseline.
                def name_baseline(page):
                    return next(s['origin'][1] for b in page.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].startswith('Richard Marlon Balestrim'))
                self.assertAlmostEqual(name_baseline(doc[0]),name_baseline(reference[0]),delta=.1)
                divider=[d for d in doc[0].get_drawings() if abs(d['rect'].x0-297.5)<.1 and d['rect'].height>90]
                self.assertEqual(len(divider),1)
                self.assertAlmostEqual(divider[0]['rect'].y0,57,delta=.1)
                self.assertAlmostEqual(divider[0]['rect'].y1,149,delta=.1)
                for page in doc:
                    markers=[d for d in page.get_drawings() if 3.9<d['rect'].width<4.1 and 3.9<d['rect'].height<4.1]
                    self.assertGreater(len(markers),10)
                    for marker in markers:self.assertAlmostEqual(marker['rect'].x0,60.7,delta=.1)
                first=doc[0].get_text('dict')['blocks']
                fonts={span['font'] for block in first for line in block.get('lines',[]) for span in line['spans']}
                self.assertTrue(any('BoldItalic' in f for f in fonts))
                self.assertTrue(any('Italic' in f and 'Bold' not in f for f in fonts))


if __name__=='__main__':unittest.main()
