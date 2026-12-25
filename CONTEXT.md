# Manter as duas superfícies públicas

O [README](README.md) aparece no perfil do GitHub. O site é HTML estático e tem quatro entradas independentes; editar o README não altera o site.

| Público | Português | Inglês |
|---|---|---|
| Portfólio e demonstrações | [Página inicial](index.html) | [Home](en/index.html) |
| Resumo para recrutadores | [Recrutador](recrutador/index.html) | [Recruiter](en/recruiter/index.html) |

**Curadoria para vagas.** Prioridade: LuminaFlow (Power BI), Mercora (financeiro), AisleFlow (operações) e SignalPath (dados). O painel Clearline atende CX; NextGen é complemento técnico. O arquivo de demonstrações mantém os seis identificadores legados e não fica na navegação principal. O conteúdo do arquivo só abre por escolha explícita, inclusive URL legada `?demo=`. O lab não deve tornar a ser a vitrine principal. Use os quatro atalhos do resumo para currículos: PT `/recrutador/#bi`, `#financeiro`, `#operacoes`, `#cx`; EN `/en/recruiter/#bi`, `#finance`, `#operations`, `#cx`. Conserve as âncoras ao editar. Verifique a evidência de cada case no repositório, sem atribuir estudos a empregadores. A página fica no ar no mesmo endereço; não requer nova implantação de demos.

**Entradas.** Para atualizar um projeto, use o repositório ou demo já vinculado como fonte e abra o par de páginas pertinente. Para uma mudança de estilo, comece por [styles.css](styles.css) e [visual-refresh.css](visual-refresh.css); o [seletor de demos](portfolio.js) é compartilhado pelas duas páginas iniciais. As [capas conceituais](assets/editorial-v1/README.md) e a [captura real de MarginOps](assets/marginops/README.md) têm funções diferentes.

**Processo e saída.** Atualize o par PT/EN quando o fato vale nos dois idiomas. Só altere o perfil ou o resumo curto se também apresentarem esse fato. Preserve as rotas, os identificadores das demos (`?demo=`) e os caminhos relativos de CSS, JS e imagens. A entrega é o próprio Markdown, HTML ou recurso alterado; não há etapa de compilação no repositório. A demo externa continua no projeto de origem.

**Fontes e limites.** Cada afirmação numérica no perfil começa pelo [inventário de evidências](docs/project-evidence.md), não por uma alteração pendente em outro projeto. Diferencie experiência profissional, trabalho de portfólio, repositório público e disponibilidade do serviço de demonstração. O resumo deve apontar para provas que possam ser lidas sem abrir um painel.

**Aceite local.** Siga as [verificações estáticas e o preview](docs/static-release.md) no endereço real do projeto: `/victorn198/`. A [suíte de navegação](tests/browser/README.md) verifica navegação sem JS, por teclado, troca de idioma, contato profissional e falha da prévia externa. Abrir a página, rolar e compartilhar `?demo=` não devem carregar serviços de terceiros. Isso só acontece mediante ação do visitante. Uma janela incorporada que não abre não deve bloquear o link direto nem a evidência.

**Quando reconsiderar a arquitetura.** Veja a [decisão sobre as quatro páginas estáticas](docs/portfolio-review.md). Alterar o perfil não publica os repositórios de demonstração. Rodar os testes não implanta este site.
