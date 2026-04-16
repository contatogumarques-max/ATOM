Atualiza o Dashboard de Recrutamento no Notion com dados frescos de todos os pipelines.

## Bancos de Dados

- **AE Brasil**: `https://www.notion.so/3226a7adf4e8801481eef192caad9ac6`
- **Field Marketing Jr.**: `https://www.notion.so/3306a7adf4e880e7a3b4c3c24e8521d0`
- **Product Marketing**: `https://www.notion.so/3336a7adf4e880a19bead52318dec37a`
- **Partner Specialist**: `https://www.notion.so/33e6a7adf4e880d58e70c1b00bee0df8`

**Dashboard (destino):** ID `3446a7ad-f4e8-81ed-9979-c644068e9016`

## Funil de Etapas

**Padrão:** Contactado → Respondió → Phone Screening → Technical Interview → Role Play / Challenge → Reference Check → Cultural Fit

**Product Marketing** (Challenge vem ANTES da Technical Interview):
Contactado → Respondió → Phone Screening → Challenge → Technical Interview → Reference Check → Cultural Fit

## Passos

1. Use `notion-fetch` em cada um dos 4 bancos de dados para listar todos os candidatos.
2. Use `notion-fetch` em cada página de candidato para obter: nome, etapa atual, etapa final, motivo de recusa, estado (para BR) ou país (para LATAM), score e qualquer outro campo relevante.
3. Analise:
   - Quantos candidatos ativos por etapa em cada vaga
   - Motivos de recusa acumulados
   - Distribuição geográfica dos candidatos ativos e histórico
   - Gargalos de conversão (etapa com mais saídas)
   - Prioridade de cada vaga (P1 = pipeline vazio ou sem backup, P2 = em andamento saudável)
4. Atualize o dashboard usando `notion-update-page` com `command: replace_content` e `allow_deleting_content: true`, reconstruindo todo o conteúdo com:
   - Tabela de status geral (vagas × ativos × status × prioridade)
   - Alertas críticos (vagas P1)
   - Análise detalhada por vaga: funil atual, motivos de recusa, gargalo, foco geográfico
   - Tabela de próximas ações priorizadas
   - Rodapé com timestamp da atualização no formato: `*Atualizado automaticamente às HH:MM do dia DD/MM/YYYY.*`
