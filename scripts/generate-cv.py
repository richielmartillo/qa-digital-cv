"""Generate EN/ES using the measured EBAC layout of the immutable public PT PDF.

Requires reportlab and Arial TTF files (CV_FONT_DIR or Windows Fonts).
Coordinates are points from the top of the PT page. Translation may wrap, but
never reduces font size: overflow raises an error before publishing either PDF.
"""
from html import escape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfdoc import PDFString
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'assets/cv'
WIDTH, HEIGHT = 596, 842
LEFT, RIGHT = 42.52, 554
LEADING = 11.499


class Links(HTMLParser):
    """Only authorized links already present in the public curriculum."""
    def __init__(self):
        super().__init__()
        self.links = {}
        self.url = None

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.url = dict(attrs).get('href')

    def handle_data(self, text):
        if self.url and self.url.startswith('https://'):
            self.links[text.strip()] = self.url

    def handle_endtag(self, tag):
        if tag == 'a':
            self.url = None


def register_fonts():
    directory = Path(os.environ.get('CV_FONT_DIR', 'C:/Windows/Fonts'))
    for name, file in [('Arial', 'arial.ttf'), ('Arial-Bold', 'arialbd.ttf'),
                       ('Arial-Italic', 'ariali.ttf'), ('Arial-BoldItalic', 'arialbi.ttf')]:
        path = directory / file
        if not path.exists():
            raise FileNotFoundError(f'{path}: set CV_FONT_DIR to Arial TTF files; no font substitution is allowed')
        pdfmetrics.registerFont(TTFont(name, str(path)))
    pdfmetrics.registerFontFamily('Arial', normal='Arial', bold='Arial-Bold',
                                 italic='Arial-Italic', boldItalic='Arial-BoldItalic')


class EBAC:
    def __init__(self, path, lang, links):
        self.lang = lang
        self.d = json.loads((ROOT / f'locales/{lang}.json').read_text(encoding='utf-8'))
        self.links = links
        self.canvas = Canvas(str(path), pagesize=(WIDTH, HEIGHT), invariant=1, initialFontName='Arial', initialFontSize=10)
        self.canvas.setTitle('Richard Marlon Balestrim - CV')
        self.canvas.setAuthor('')
        self.canvas.setCreator('qa-digital-cv')
        self.canvas._doc.Catalog.Lang = PDFString(lang)

    def text(self, value, x, baseline, font='Arial', size=10, align='left'):
        c = self.canvas
        c.setFont(font, size)
        getattr(c, {'left': 'drawString', 'center': 'drawCentredString', 'right': 'drawRightString'}[align])(x, HEIGHT-baseline, value)

    def rule(self, x, right, y):
        self.canvas.setLineWidth(1)
        self.canvas.line(x, HEIGHT-y, right, HEIGHT-y)

    def section(self, key, top, baseline):
        c = self.canvas
        c.setFillColorRGB(.8745, .8745, .8745)
        c.rect(43, HEIGHT-top-13, 511, 13, fill=1, stroke=0)
        c.setFillColorRGB(0, 0, 0)
        self.text(self.d[key], LEFT, baseline, 'Arial-Bold')

    def para(self, value, baseline, *, bullet=False, bold_prefix=False, link=None,
             font='Arial', justify=False, limit=820):
        markup = escape(value)
        if bold_prefix:
            prefix, sep, rest = value.partition(':')
            if not sep:
                raise ValueError('Missing qualification label')
            markup = f'<b>{escape(prefix)}:</b>{escape(rest)}'
        if link:
            markup = f'<link href="{escape(link, quote=True)}" color="#1155cc"><u>{markup}</u></link>'
        x = 78.55 if bullet else LEFT
        style = ParagraphStyle('EBAC', fontName=font, fontSize=10, leading=LEADING,
                               alignment=TA_JUSTIFY if justify else 0)
        p = Paragraph(markup, style)
        _, height = p.wrap(RIGHT-x, HEIGHT)
        last = baseline + height - LEADING
        if last + 3 > limit:
            raise ValueError(f'Translation exceeds its layout region: {value[:60]} (bottom {last+3:.1f} > {limit})')
        p.drawOn(self.canvas, x, HEIGHT-(baseline-10)-height)
        if bullet:
            self.canvas.circle(62.7, HEIGHT-baseline+3, 2, stroke=0, fill=1)
        return last + LEADING

    def items(self, keys, baselines, *, limit, bold_prefix=False):
        next_y = 0
        for key, baseline in zip(keys, baselines, strict=True):
            next_y = self.para(self.d[key], max(next_y, baseline), bullet=True,
                               bold_prefix=bold_prefix, limit=limit)
        return next_y

    def dated(self, title, date, baseline, *, bold=False, right=536):
        font = 'Arial-Bold' if bold else 'Arial'
        if pdfmetrics.stringWidth(title, font, 10) + pdfmetrics.stringWidth(date, 'Arial-Bold', 10) + 12 > right-LEFT:
            raise ValueError(f'Title/date collision: {title}')
        self.text(title, LEFT, baseline, font)
        self.text(date, right, baseline, 'Arial-Bold', align='right')
        self.rule(43, right, baseline+1.3)

    def job(self, key, baseline, role_y, italic=False):
        match = re.fullmatch(r'(.+?) ((?:\w+/)?202[26] [–-] \S+) (.+)', self.d[key])
        if not match:
            raise ValueError(f'Cannot split job title/date/role: {key}')
        company, date, role = match.groups()
        self.dated(company, date, baseline)
        self.para(role, role_y, font='Arial-BoldItalic' if italic else 'Arial-Bold', limit=role_y+4)

    def project(self, key, baseline, right=541):
        match = re.fullmatch(r'(.+?) (\S+/2026)(?: (.+))?', self.d[key])
        if not match:
            raise ValueError(f'Cannot split project title/date: {key}')
        title, date, subtitle = match.groups()
        self.dated(title, date, baseline, bold=True, right=right)
        return subtitle

    def render(self):
        d = self.d
        self.text('Richard Marlon Balestrim', 170, 98.9, size=20, align='center')
        for label, value, label_y, url_y in [
            ('Linkedin:', 'www.linkedin.com/in/richard-marlon-balestrim', 112.5, 124),
            ('GitHub:', 'github.com/richielmartillo/qa-portfolio', 135.5, 147)]:
            self.text(label, 170, label_y, align='center')
            x = 170-pdfmetrics.stringWidth(value, 'Arial', 10)/2
            self.canvas.setFillColorRGB(.0667, .3333, .8)
            self.text(value, x, url_y)
            self.canvas.setStrokeColorRGB(.0667, .3333, .8)
            end = x+pdfmetrics.stringWidth(value, 'Arial', 10)
            self.rule(x, end, url_y+1.5)
            self.canvas.linkURL(self.links[value], (x, HEIGHT-url_y-2, end, HEIGHT-url_y+10), relative=0)
            self.canvas.setFillColorRGB(0, 0, 0)
            self.canvas.setStrokeColorRGB(0, 0, 0)
        self.canvas.line(297.5, HEIGHT-57, 297.5, HEIGHT-149)
        self.text(d['current007'], 434.4, 121.2, align='center')
        self.text(d['t023'], 434.4, 134.7, align='center')
        self.text(d['current021'], 297.5, 179, size=9, align='center')
        self.text(d['current029'], 297.5, 195.9, size=16, align='center')
        self.section('current022', 211, 220.2)
        self.para(d['t037'], 243.7, justify=True, limit=289)
        self.items([f'current{i:03}' for i in range(30,34)], [301.7,324.7,347.7,370.7], limit=393, bold_prefix=True)
        self.section('current023', 396, 405.7)
        self.items(['current034','current035'], [419.2,444.2], limit=457)
        self.section('current024', 460, 469.2)
        self.job('current008', 492.2, 503.7, italic=True)
        next_y = self.items([f'current{i:03}' for i in range(39,43)], [515.2,526.7,538.2,549.7], limit=568)
        shift = max(0, next_y + LEADING - 572.7)
        self.job('current009', 572.7 + shift, 595.7 + shift)
        self.items(['current043','current044','current045'], [607.2 + shift,630.2 + shift,641.7 + shift], limit=699)
        self.section('current025', 703, 712.1)
        subtitle = self.project('current010', 735.1)
        self.para(subtitle, 758.1, font='Arial-Italic', limit=770)
        y = self.items(['current011','current012'], [781.1,804.1], limit=814)
        self.para('testes-e2e-cypress', max(815.6,y), bullet=True, link=self.links['testes-e2e-cypress'])
        self.canvas.showPage()
        self.project('current013', 67.8)
        self.items(['current014','current015'], [90.8,125.3], limit=146)
        self.para(d['current016'], 150.3, bullet=True, link=self.links['Hub de Leitura - Testes de API com Postman'], limit=164)
        self.project('current017', 175.3)
        y = self.para(d['current018'], 198.3, bullet=True, limit=240)
        y = self.para('JavaScript, Node.js, Express, Jest, Supertest, Swagger, HTML5, CSS3 '+('and' if self.lang == 'en' else 'y')+' Git.', max(y,244.3), bullet=True, limit=252)
        self.para('exercicio-js', max(y,255.8), bullet=True, link=self.links['exercicio-js'], limit=270)
        self.section('current026', 295, 304.3)
        self.items(['current036','current037','current038'], [317.8,331.3,344.8], limit=361)
        self.section('current027', 360, 369.8)
        self.para(d['current046'], 384.3, bullet=True, limit=422)
        self.section('current028', 424, 433.3)
        self.items([f'course{i}' for i in range(8)], [446.8+13.499*i for i in range(8)], limit=555)
        self.section('current047', 557, 566.3)
        self.items(['internationalOne','internationalTwo','internationalThree'], [579.8,604.8,629.8], limit=820)
        self.canvas.save()


def main():
    register_fonts()
    links = Links()
    links.feed((ROOT/'index.html').read_text(encoding='utf-8'))
    # Stage both translations: a layout error must not replace a published file.
    with TemporaryDirectory() as stage:
        for lang, suffix in [('es-AR','ES'),('en','EN')]:
            EBAC(Path(stage)/f'{suffix}.pdf', lang, links.links).render()
        for suffix in ['ES','EN']:
            shutil.copyfile(Path(stage)/f'{suffix}.pdf', DEST/f'Richard_Marlon_Balestrim_CV_{suffix}.pdf')
    shutil.copyfile(DEST/'curriculo-richard-balestrim.pdf', DEST/'Richard_Marlon_Balestrim_CV_PT.pdf')


if __name__ == '__main__':
    main()
