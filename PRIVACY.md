# Privacidade do currículo público

O telefone foi removido do HTML, dos seis PDFs versionados (incluindo o download atual e as versões arquivadas) e do código de geração. Nos PDFs, foi aplicada redação definitiva do texto, com regravação completa dos arquivos; não foi apenas coberto visualmente. O e-mail e os demais dados do currículo permanecem.

O PDF original na pasta Downloads não foi alterado. O histórico Git, caches e downloads anteriores podem conservar o telefone; esta atualização modifica os arquivos publicados atuais, sem reescrever o histórico.

Validação na raiz do portfólio:

```powershell
python qa-digital-cv/tests/updated-cv.py
node --test qa-digital-cv/tests/verify.mjs
```

A verificação compara o texto completo da página com o PDF de download e verifica a ausência do telefone e de links telefônicos na página e em todos os PDFs versionados. Os testes antigos de tradução e de hashes dos PDFs originais se referem à versão anterior e não são verificações da publicação atual.
