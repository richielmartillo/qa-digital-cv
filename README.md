# Currículo digital — Richard Marlon Balestrim

Atualizado a partir do PDF fornecido em 25/12/2026. Textos e seções seguem o documento. As datas dos três projetos foram atualizadas, por solicitação do titular, para junho/2026, julho/2026 e agosto/2026. O arquivo original em Downloads permanece intacto. O telefone foi removido da página e de todos os PDFs versionados; a cópia para download está em `assets/cv/curriculo-richard-balestrim.pdf`.

Abra `index.html` no navegador ou execute `python -m http.server 8000` na raiz do portfólio e acesse http://localhost:8000/qa-digital-cv/.

A interface oferece português, espanhol e inglês pelo seletor de idioma, com traduções do conteúdo atualizado. A escolha é salva no navegador. O download acompanha o idioma ativo usando os PDFs PT, ES e EN em assets/cv, com caminhos relativos. Os PDFs traduzidos existentes foram reutilizados; contatos pessoais foram removidos dos PDFs públicos.

Verificações: `python qa-digital-cv/tests/updated-cv.py` (requer PyMuPDF) e `node --test qa-digital-cv/tests/verify.mjs`, executados na raiz do portfólio. Os testes antigos de tradução e geração de PDFs referem-se à versão anterior.

Validação visual em Chrome: `node qa-digital-cv/tests/check-updated-browser.mjs` (1440 e 390 px; capturas em `qa-digital-cv/tmp/`).
