# Manter as duas superfícies públicas

O [README](README.md) aparece no perfil do GitHub. O site é HTML estático e tem quatro entradas independentes; editar o README não altera o site.

| Público | Português | Inglês |
|---|---|---|
| Portfólio e demonstrações | [Página inicial](index.html) | [Home](en/index.html) |
| Resumo para recrutadores | [Recrutador](recrutador/index.html) | [Recruiter](en/recruiter/index.html) |

**Entradas.** Para atualizar um projeto, use o repositório ou demo já vinculado como fonte e abra o par de páginas pertinente. Para uma mudança de estilo, comece por [styles.css](styles.css) e [visual-refresh.css](visual-refresh.css); o [seletor de demos](portfolio.js) é compartilhado pelas duas páginas iniciais. As [capas conceituais](assets/editorial-v1/README.md) e a [captura real de MarginOps](assets/marginops/README.md) têm funções diferentes.

**Processo e saída.** Atualize o par PT/EN quando o fato vale nos dois idiomas. Só altere o perfil ou o resumo curto se também apresentarem esse fato. Preserve as rotas, os identificadores das demos (`?demo=`) e os caminhos relativos de CSS, JS e imagens. A entrega é o próprio Markdown, HTML ou recurso alterado; não há etapa de compilação no repositório. A demo externa continua no projeto de origem.

**Aceite.** A partir da raiz, sirva uma cópia local com `python -m http.server 8000 --bind 127.0.0.1`. Abra `/`, `/en/`, `/recrutador/` e `/en/recruiter/`; faça a troca de idioma e confira se folha de estilo e imagens carregaram. Se o seletor mudou, navegue em PT e EN com as setas e reabra o link com `?demo=`: seleção e destino para abrir a demo devem coincidir. Para mudança apenas no perfil, revise a prévia do README nos dois idiomas. Não é preciso publicar para verificar uma alteração local.
