# Currículo digital — Richard Marlon Balestrim

Atualizado a partir do PDF fornecido em 25/12/2026. Textos e seções seguem o documento. As datas dos três projetos foram atualizadas, por solicitação do titular, para junho/2026, julho/2026 e agosto/2026. O arquivo original em Downloads permanece intacto. O telefone foi removido da página e de todos os PDFs versionados; a cópia para download está em `assets/cv/curriculo-richard-balestrim.pdf`.

Abra `index.html` no navegador ou execute `python -m http.server 8000` na raiz do portfólio e acesse http://localhost:8000/qa-digital-cv/.

A interface oferece português, espanhol e inglês pelo seletor de idioma, com traduções do conteúdo atualizado. A escolha é salva no navegador. O download acompanha o idioma ativo usando os PDFs PT, ES e EN em assets/cv, com caminhos relativos. Os PDFs EN e ES são gerados por `scripts/generate-cv.py` com um template compartilhado que reproduz as medidas do PDF PT: Arial incorporada, cabeçalho em duas colunas, barras cinzas, listas e organização em duas páginas. O PDF PT é preservado byte a byte. Os textos traduzidos vêm de `locales/en.json` e `locales/es-AR.json`; o catálogo antigo em `documents/translations/cv.json` não é utilizado. Contatos pessoais permanecem removidos dos PDFs públicos.

Geração e verificações, executadas na pasta `qa-digital-cv` (Python: reportlab, PyMuPDF e pypdf; Node e Chrome para integração):

```powershell
python scripts/generate-cv.py
python scripts/review-cv.py
python -m unittest discover -s tests -p 'test_*.py'
python tests/updated-cv.py
node --test tests/verify.mjs tests/i18n.mjs tests/download.mjs tests/privacy.mjs tests/official-cv.mjs tests/sync-locales.mjs
```

A geração exige `arial.ttf`, `arialbd.ttf`, `ariali.ttf` e `arialbi.ttf` em `C:/Windows/Fonts`, ou no diretório indicado por `CV_FONT_DIR`. Não há substituição silenciosa de fonte ou redução de tamanho para encaixar texto. Traduções que ultrapassem a região reservada interrompem a geração antes da cópia dos PDFs. Alterações futuras de conteúdo podem exigir ajustes de espaçamento e nova revisão visual.

A revisão renderiza as seis páginas a 144 dpi em `output/pdf/visual-regression/comparison.html`. O argumento opcional `--before-dir` recebe uma pasta de PDFs públicos anteriores com os nomes padrão para acrescentar comparações antes/depois. Esses artefatos ficam ignorados pelo Git. Os testes comparam dimensões, barras, fontes, alinhamento do cabeçalho, marcadores, limites e sobreposição, sem exigir igualdade de pixels dos textos traduzidos.

Para integração, execute `python -m http.server 8765 --bind 127.0.0.1` e, em outro terminal, `node tests/run-browser.mjs` e `node tests/check-updated-browser.mjs`. O primeiro cobre os downloads nos três idiomas, dois temas e duas larguras. O segundo verifica conteúdo atualizado, menu e tema em 1440 e 390 px.

O pypdf emite avisos sobre entradas Unicode não utilizadas do PDF PT original. O documento renderiza e os testes de texto passam; ele permanece intacto conforme o requisito de preservação.

Validação visual em Chrome: `node qa-digital-cv/tests/check-updated-browser.mjs` (1440 e 390 px; capturas em `qa-digital-cv/tmp/`).
