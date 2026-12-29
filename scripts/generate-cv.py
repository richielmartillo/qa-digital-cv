"""Generate public PDFs from the current HTML and its shared translation catalogs."""
from pathlib import Path
from html.parser import HTMLParser
from html import escape
import re
import json, shutil
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfdoc import PDFString
ROOT=Path(__file__).resolve().parents[1]
class Content(HTMLParser):
 def __init__(self, catalog, pt):
  super().__init__(); self.active=False; self.stack=[]; self.blocks=[]; self.catalog=catalog; self.pt=pt; self.current=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='main': self.active=True
  if not self.active:return

  if tag=='br':
   if self.current:self.current[1]+=' ' if self.current[0]=='h1' else ' | '
   return
  keys=a.get('data-i18n','').split(); self.stack.append((tag,keys,a))
  if tag in ['h1','h2','h3','p','li']:self.current=[tag,'']
 def handle_data(self,text):
  if not self.active or self.current is None:return
  value=text.strip()
  for _,keys,_ in reversed(self.stack):
   for key in keys:
    if value==self.pt.get(key):text=self.catalog[key]
  self.current[1]+=text+' '
 def handle_endtag(self,tag):
  if tag=='main':self.active=False
  if not self.active:return
  if self.current and tag==self.current[0]:self.blocks.append(self.current);self.current=None
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i][0]==tag:self.stack=self.stack[:i];break

def main():
 pt=json.loads((ROOT/'locales/pt-BR.json').read_text(encoding='utf-8'))
 for lang,suffix in [('es-AR','ES'),('en','EN')]:
  catalog=json.loads((ROOT/f'locales/{lang}.json').read_text(encoding='utf-8'));parser=Content(catalog,pt);parser.feed((ROOT/'index.html').read_text(encoding='utf-8'))
  styles=getSampleStyleSheet();styles.add(ParagraphStyle('CV',fontName='Helvetica',fontSize=10,leading=12,spaceAfter=4));story=[]
  for tag,text in parser.blocks:
   if text.strip()==catalog['current025']:story.append(PageBreak())
   style=styles['CV']
   if tag=='h1':style=styles['Heading1']
   elif tag in ['h2','h3']:style=ParagraphStyle('section',parent=styles['CV'],fontName='Helvetica-Bold',backColor=colors.HexColor('#dddddd'),spaceBefore=6)
   markup=escape(text)
   anchors=re.findall(r'<a href="(https://[^" ]+)"[^>]*>([^<]+)</a>',(ROOT/'index.html').read_text(encoding='utf-8'))
   destinations={label:url for url,label in anchors if label.startswith(('www.','github.com/'))}
   if destinations:
    markup=re.sub('|'.join(re.escape(label) for label in destinations),lambda match:'<link href="'+destinations[match[0]]+'" color="blue">'+match[0]+'</link>',markup)
   for url,label in anchors:
    if text.strip()==label:markup='<link href="'+url+'" color="blue">'+escape(text)+'</link>'
   story.append(Paragraph(markup,style))
  for url,label in anchors:
   if '/richielmartillo/' in url and not url.endswith('/qa-portfolio'):
    story.append(Paragraph('<link href="'+url+'" color="blue">'+escape(url)+'</link>',styles['CV']))
  def language_canvas(*args, **kwargs):
   canvas=Canvas(*args, **kwargs);canvas._doc.Catalog.Lang=PDFString(lang);return canvas
  SimpleDocTemplate(str(ROOT/f'assets/cv/Richard_Marlon_Balestrim_CV_{suffix}.pdf'),pagesize=(595.28,841.89),rightMargin=42,leftMargin=42,topMargin=32,bottomMargin=32,title='Richard Marlon Balestrim - CV',author='').build(story,canvasmaker=language_canvas)
 shutil.copyfile(ROOT/'assets/cv/curriculo-richard-balestrim.pdf',ROOT/'assets/cv/Richard_Marlon_Balestrim_CV_PT.pdf')
if __name__=='__main__':main()
