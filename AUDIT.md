# Auditoria final de estabilização — 29/12/2026

## Parecer
Pronto para versionamento e publicação no escopo validado: download por idioma, dois temas e Chrome desktop/smartphone emulado. Nenhum teste terminou reprovado ou ignorado na execução final. Não houve commit, push, exclusão de PDF, mudança de design ou instalação de dependências. A publicação real e navegadores não executados continuam fora da certificação.

## Resultados finais
498 verificações/cenários aprovados, zero reprovados na execução final, sem contar subassertions e repetições intermediárias. Esse total agrupa unidades diferentes, detalhadas abaixo:

| Execução | Quantidade | Resultado |
|---|---:|---|
| Node: download.mjs, i18n.mjs, privacy.mjs, official-cv.mjs, verify.mjs | 26 testes | 26 aprovados |
| Python: test_pdfs.py | 6 testes | 6 aprovados |
| Python: updated-cv.py | 3 testes | 3 aprovados |
| Chrome: tests/browser.html via run-browser.mjs | 442 verificações | 442 aprovadas |
| Chrome: matriz de arquivos efetivamente salvos | 12 cenários | 12 aprovados |
| Chrome: check-updated-browser.mjs | 8 grupos | 8 aprovados |
| sync-locales.mjs --check | 1 verificação | aprovada |

Comandos finais: node --test com os cinco arquivos de testes acima; python -m unittest discover -s qa-digital-cv/tests -p 'test_*.py'; python qa-digital-cv/tests/updated-cv.py; node qa-digital-cv/tests/sync-locales.mjs --check; node qa-digital-cv/tests/run-browser.mjs; node qa-digital-cv/tests/check-updated-browser.mjs.

## Investigação individual das falhas legadas

| Falha original | Classificação | Causa e tratamento |
|---|---|---|
| Node official-cv: cópia oficial/hash | Teste obsoleto | Usava documento histórico anterior à sanitização. Referência alterada para o PT mais recente; preservadas igualdade byte a byte, hash fixo revisado e assinatura PDF. |
| Node official-cv: fatos e cursos | Teste obsoleto | Exigia Senado/2016 e chaves antigas de cursos. Agora exige fatos atuais, os oito cursos visíveis, três datas de projetos e métricas reais Jest/Supertest. |
| Node verify: recurso oficial | Teste obsoleto | Exigia nome estático curriculo-richard-balestrim.pdf no botão. Agora exige o PT canônico; continua verificando existência de todos os recursos locais. |
| Python contatos PT | Teste obsoleto | Exigia e-mail privado, Senado e projeto antigo. Exige agora nomes/tecnologias atuais, ausência de contato privado e cinco links autorizados. |
| Python contatos ES | Teste obsoleto + regressão funcional revelada | Expectativas antigas iguais às de PT; após atualização, detectou destino incorreto do portfólio. Corrigido o gerador para usar href autorizado do HTML. |
| Python contatos EN | Teste obsoleto + regressão funcional revelada | Mesmo problema de ES; correção e assertions preservadas. |
| Python texto integral ES | Teste obsoleto + regressão funcional revelada | Comparava corpus histórico documents/translations/cv.json. Agora compara todas as chaves de conteúdo efetivamente usadas em main; mantida exigência /Lang, ausente no gerador atual e restaurada. |
| Python texto integral EN | Teste obsoleto + regressão funcional revelada | Mesmo problema de ES; conteúdo atual integral e /Lang=en verificados. |
| Python organização/fontes/limites | Teste obsoleto | Exigia projetos antigos na página 1 e Arial. Layout atual tem projetos na página 2 e Helvetica padrão PDF. Preservadas seções por página, limites físicos e integridade de fontes incorporadas quando aplicável. Margem superior conferida contra os 32 pt do gerador. |
| Python PT inalterado | Teste obsoleto | Fonte e hash históricos. Agora congela referência sanitizada atual e exige cópia PT idêntica. |
| Python estrutura ES | Teste obsoleto | Limite arbitrário de 10 KB não mede integridade de PDF com fontes padrão. Substituído por assinatura e EOF válidos; mantidos parser estrito, A4, duas páginas, ausência de criptografia/reparo, conteúdo mínimo por página e renderização. |
| Python estrutura EN | Teste obsoleto | Mesma causa e tratamento de ES. |

Nenhuma das 12 falhas originais foi atribuída ao ambiente. Uma execução exploratória do runner detectou 404 de favicon no harness tests/browser.html: corrigida referência ao favicon existente, sem filtrar o erro. O runner check-updated-browser.mjs também tinha expectativa obsoleta de download estático; atualizado para o arquivo de cada idioma. Não foram excluídos testes nem usados skip/expectedFailure.

## Matriz de download executada

Chrome headless via CDP, HTTP local; arquivos salvos em diretórios exclusivos por viewport e tema. Cada cenário valida nome exato, dois marcadores do idioma extraídos do PDF salvo, duas páginas, SHA-256 idêntico à origem e ausência de erros Runtime/console/Log capturados. A suíte Python complementa a checagem com conteúdo integral dos catálogos visíveis.

| Ambiente | Tema | PT | ES | EN |
|---|---|---|---|---|
| Desktop 1280×900 | futurista | aprovado | aprovado | aprovado |
| Desktop 1280×900 | minimalista | aprovado | aprovado | aprovado |
| Smartphone emulado 375×900 | futurista | aprovado | aprovado | aprovado |
| Smartphone emulado 375×900 | minimalista | aprovado | aprovado | aprovado |

Evidência: tmp/cv-browser-dhoHaM/results.txt, matrix.json e downloads/ (12 arquivos). Nenhum erro de console capturado na matriz final.

## Regressão e privacidade
- Navegação, foco, Escape, menu móvel, seleção consecutiva de idiomas, armazenamento restrito, temas, impressão nativa, movimento reduzido, contraste das paletas e tratamento de falhas de download exercitados nas suítes.
- Responsividade: 320, 375, 700, 768, 1024 e 1280 px no browser.html; 1440 e 390 px no runner adicional. Sem overflow/colisão detectados pelos checks existentes.
- Seis PDFs: teste persistente verifica texto, metadados e anotações/links contra e-mail, mailto, tel e padrão do telefone anteriormente removido. Nome, cidade e URLs profissionais públicas são preservados. Testes dos downloads exigem LinkedIn, portfólio e três projetos.
- git diff --check aprovado. git status --short e git diff --stat revisados: alterações limitadas ao currículo, sanitização, geração, traduções, testes e documentação. Nenhum CSS/framework alterado; seis PDFs preservados.

## Inventário dos seis PDFs — nenhum excluído

| Caminho | Papel | Uso atual |
|---|---|---|
| assets/cv/Richard_Marlon_Balestrim_CV_PT.pdf | Aplicação | Download PT; idêntico à referência atual |
| assets/cv/Richard_Marlon_Balestrim_CV_ES.pdf | Aplicação | Download ES regenerado do HTML/catálogos atuais |
| assets/cv/Richard_Marlon_Balestrim_CV_EN.pdf | Aplicação | Download EN regenerado do HTML/catálogos atuais |
| assets/cv/curriculo-richard-balestrim.pdf | Referência | PT mais recente; fonte do gerador e testes, URL preservada |
| assets/cv/Richard_Marlon_Balestrim_CV.pdf | Histórico | Versão antiga sanitizada; não utilizada no download atual |
| Richard Balestrim (Atualizado).docx.pdf | Histórico | Documento antigo sanitizado; não é referência editorial atual |

Somente três são necessários ao fluxo de download. Referência e históricos permanecem publicados para não interromper URLs sem autorização. documents/translations/cv.json é corpus histórico, não a fonte atual dos PDFs.

## Arquivos modificados
Nesta estabilização: scripts/generate-cv.py; PDFs ES/EN; tests/official-cv.mjs, verify.mjs, test_pdfs.py, run-browser.mjs, check-updated-browser.mjs, browser.html; AUDIT.md. O gerador acrescenta /Lang e corrige o destino do portfólio, sem alterar estilo/estrutura do site.

Diff acumulado das etapas: README.md; index.html; js/locales.js; locales/pt-BR.json, es-AR.json, en.json; os seis PDFs inventariados; scripts/generate-cv.py; tests/browser.html, check-updated-browser.mjs, i18n.mjs, official-cv.mjs, privacy.mjs, run-browser.mjs, test_pdfs.py, updated-cv.py, verify.mjs; .gitattributes; AUDIT.md. .gitattributes protege PDFs de conversão de finais de linha. Arquivos de evidência em tmp não compõem o diff versionado.

## Não executados e riscos residuais
- Dispositivos físicos, Safari/iOS e Firefox; smartphone foi emulado no Chrome.
- Publicação efetiva no GitHub Pages. Caminhos relativos resolvidos em teste unitário sob subdiretório e recursos exercitados via HTTP local.
- Busca forense de dados desconhecidos em anexos/streams binários; privacidade verificada por conteúdo extraído, metadados e links.
- pypdf emite avisos de linhas CMap ímpares no PDF português de referência. Todos os checks de conteúdo, renderização, assinatura e parser passaram; referência foi preservada. Não há alegação de conformidade PDF/A.
- O timeout observado na auditoria anterior não se repetiu na matriz final; testes dependem de disponibilidade local de Chrome, servidor HTTP e bibliotecas Python já existentes.
- PDF ES/EN mantém layout profissional simples de duas páginas; não replica exatamente a diagramação PT. A última correção alterou apenas metadado e destino de link.
