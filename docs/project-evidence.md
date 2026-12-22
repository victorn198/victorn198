# Fontes dos projetos

Estes são projetos de portfólio. Os números descrevem recortes de dados, não resultados obtidos para clientes. Os links abaixo apontam para as revisões da branch principal consultadas. Um link de demonstração não comprova que o serviço está disponível, que executa essa revisão ou que houve implantação em produção.

| Projeto | Fonte | O que comprova |
|---|---|---|
| SignalPath | [Reconciliação do GA4](https://github.com/victorn198/signalpath-growth-intelligence/blob/2e39cd3bcd11036922d1698c0f813c944ffd7e31/docs/POST_EXPORT_RECONCILIATION.md) | O arquivo de sessões tem 360.974 linhas, 360.129 pares distintos de usuário e sessão e representa 4.295.584 eventos. A amostra é histórica e ofuscada. A soma de participações de produtos em pedidos não identifica pedidos únicos. |
| AisleFlow | [Fonte, modelo e limites](https://github.com/victorn198/aisleflow-retail-planning/blob/d3b7b2a23b37abc2225f5eb9d7e8f74c02db6513/README.md) · [Posições de estoque](https://github.com/victorn198/aisleflow-retail-planning/blob/d3b7b2a23b37abc2225f5eb9d7e8f74c02db6513/public/data/mart_inventory_risk.parquet) | 50.447 combinações distintas de loja e produto: 40 lojas, 2.326 produtos. Prazo de entrega e pedido mínimo não estão na fonte. |
| Clearline | [Registros de reclamações](https://github.com/victorn198/clearline-service-intelligence/blob/4068649bc511238b718398078e59584ac4ae4aff/public/data/mart_complaints.parquet) · [Laboratório de classificação](https://github.com/victorn198/clearline-service-intelligence/blob/4068649bc511238b718398078e59584ac4ae4aff/src/semantic/CONTEXT.md) | São 74.076 identificadores distintos **recebidos** entre 1 e 7 de janeiro de 2025. O laboratório de revisão de textos e o painel operacional têm propósitos diferentes. A fonte não conta clientes expostos. |
| MarginOps | [Manifesto Contoso](https://github.com/victorn198/marginops-hex/blob/0abc5f94c1f5af848894b783c9b7ff919fccdce2/data/published/manifest.json) · [Verificação por tabela](https://github.com/victorn198/marginops-hex/blob/0abc5f94c1f5af848894b783c9b7ff919fccdce2/outputs/verification/source-checks.json) | A base sintética registra 980.666 pedidos e 2.349.091 **linhas** de venda, não 2.349.091 unidades. O aplicativo é nativo do Hex e está em português. |
| LuminaFlow | [Projeto PBIP](https://github.com/victorn198/luminaflow-operational-analytics/blob/e087e77b514969532aab561a6e8d1edb6396ffea/power_bi/LuminaFlow.pbip) · [Limites do modelo](https://github.com/victorn198/luminaflow-operational-analytics/blob/e087e77b514969532aab561a6e8d1edb6396ffea/docs/decisions-and-limitations.md) | Relatório editável no Power BI Desktop com dados sintéticos, datas simuladas e moeda não informada pela fonte. A captura do relatório não comprova uma atualização no serviço Power BI. |
| NextGen | [Tour público e aplicação](https://github.com/victorn198/nextgen-analytics-platform/blob/a358a45f40683062b1aff944c19edc65b4450d7d/docs/agent-context/public-tour.md) · [Origem dos dados](https://github.com/victorn198/nextgen-analytics-platform/blob/a358a45f40683062b1aff944c19edc65b4450d7d/README.md) | O GitHub Pages apresenta o tour. O projeto completo usa PostgreSQL, dbt e FastAPI. Combina um recorte público de e-commerce com dados sintéticos de CRM, faturamento, suporte e marketing. |
| Mercora | [Dicionário de métricas](https://github.com/victorn198/mercora-commerce-intelligence/blob/8c3162acd11dcc7b3106f5202b2be87b8a575014/docs/METRIC_DICTIONARY.md) · [Roteiro de demonstração](https://github.com/victorn198/mercora-commerce-intelligence/blob/8c3162acd11dcc7b3106f5202b2be87b8a575014/docs/DEMO_GUIDE.md) | Aplicativo Dash com dados históricos da Olist. Pedidos, itens e pagamentos são granularidades diferentes. O repositório e as capturas podem ser consultados sem depender da hospedagem Plotly. |
| PortSignal | [Demonstração de operações](https://portsignal-decision-operations.amateei1957.chatgpt.site/) | A interface expõe um cenário demonstrativo, regras de prioridade e simulação de atrasos. Não é monitoramento de um porto real. |
| Metric Lab | [Demonstração de conciliação](https://metric-lab-conferencia-relatorios.amateei1957.chatgpt.site/) | O aplicativo descreve conciliação local de relatórios CSV e revisão por registro. A demonstração não comprova uso por clientes. |

As [capas editoriais](../assets/editorial-v1/README.md) são ilustrações. A [miniatura do MarginOps](../assets/marginops/README.md) é uma captura do aplicativo. Nenhuma delas substitui a fonte da métrica.

## Como conferir os números do perfil

Em uma máquina de análise com Python e DuckDB, baixe os arquivos abaixo das revisões indicadas. Preserve o nome do repositório e o caminho relativo dentro de uma mesma pasta de trabalho. Não baixe dados brutos nem publique cópias no portfólio.

- SignalPath: `public/data/mart_growth_sessions.parquet`
- AisleFlow: `public/data/mart_inventory_risk.parquet`
- Clearline: `public/data/mart_complaints.parquet`
- MarginOps: `data/published/manifest.json` e `outputs/verification/source-checks.json`

Rode `python scripts/check_profile_evidence.py --sources PASTA_DE_TRABALHO` a partir deste repositório. O comando lê os três arquivos Parquet e os dois registros do MarginOps. Confere os números do README em português e inglês; não abre os serviços externos. Sem `--sources`, a verificação compara os dois idiomas sem DuckDB. Nenhuma dessas ferramentas é carregada pelo site.
