"""Render six public CV pages at 144 dpi and build a local visual review sheet.
Run after generate-cv.py: python scripts/review-cv.py
Optional --before-dir contains the previous public EN/ES PDFs with standard names.
Outputs stay in ignored output/pdf/visual-regression; no private inputs are copied.
"""
import argparse
from html import escape
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--before-dir', type=Path)
    args = parser.parse_args()
    out = ROOT/'output/pdf/visual-regression'
    out.mkdir(parents=True, exist_ok=True)
    for suffix in ['PT','ES','EN']:
        name = f'Richard_Marlon_Balestrim_CV_{suffix}.pdf'
        with fitz.open(ROOT/'assets/cv'/name) as doc:
            for index,page in enumerate(doc):
                page.get_pixmap(matrix=fitz.Matrix(2,2), alpha=False).save(out/f'{suffix}-{index+1}.png')
        if args.before_dir and suffix != 'PT':
            with fitz.open(args.before_dir/name) as doc:
                for index,page in enumerate(doc):
                    page.get_pixmap(matrix=fitz.Matrix(2,2), alpha=False).save(out/f'before-{suffix}-{index+1}.png')
    rows = []
    for page in [1,2]:
        rows.append(f'<h2>Página {page}: referência PT / ES corrigido / EN corrigido</h2><div class="row">'+''.join(f'<figure><figcaption>{suffix} · {page}/2 · 144 dpi</figcaption><a href="{suffix}-{page}.png"><img alt="{suffix}, página {page}" src="{suffix}-{page}.png"></a></figure>' for suffix in ['PT','ES','EN'])+'</div>')
    if args.before_dir:
        for suffix in ['ES','EN']:
            for page in [1,2]:
                rows.append(f'<h2>{suffix}, página {page}: referência PT / antes / depois</h2><div class="row">'+''.join(f'<figure><figcaption>{escape(label)}</figcaption><a href="{file}"><img src="{file}" alt="{escape(label)}"></a></figure>' for label,file in [('PT referência',f'PT-{page}.png'),(f'{suffix} antes',f'before-{suffix}-{page}.png'),(f'{suffix} depois',f'{suffix}-{page}.png')])+'</div>')
    (out/'comparison.html').write_text('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Regressão visual dos currículos</title><style>body{font:16px Arial;background:#eee;margin:24px}h2{margin-top:32px}.row{display:flex;gap:16px}figure{margin:0;flex:1;min-width:0}img{width:100%;background:white}figcaption{padding:8px}a:focus{outline:3px solid blue}</style><h1>Revisão visual dos currículos</h1><p>Renderização uniforme a 144 dpi. Clique nas páginas para inspecionar em resolução integral. Textos traduzidos têm quebras legítimas; compare geometria, tipografia e hierarquia.</p>'+''.join(rows)+'</html>',encoding='utf-8')
    print(out/'comparison.html')

if __name__ == '__main__':
    main()
