Lê todas as mensagens do Slack do dia anterior e envia um resumo completo via DM para Gustavo Marques.

## Configuração

- **Destinatário:** Gustavo Marques (ID: `U0AKBH5SL3F`)
- **Canal de entrega:** DM próprio de Gustavo (ID: `D0AL9872JHW`)

## Passos

1. **Calcule a data de ontem** no formato `YYYY-MM-DD` (hoje menos 1 dia). Exemplo: se hoje é 2026-05-15, ontem é 2026-05-14.

2. **Busque todas as mensagens do dia anterior** usando `slack_search_public_and_private` com os parâmetros:
   - `query`: `after:YYYY-MM-DD before:HOJE` (substitua as datas reais)
   - `sort`: `timestamp`, `sort_dir`: `asc`
   - `limit`: 20
   - `include_context`: false
   - Pagine com `cursor` até esgotar todos os resultados (use o campo `pagination_info.cursor`)
   - Ignore mensagens com `Text` vazio ou que são apenas de bots sem conteúdo relevante

3. **Organize as mensagens por tema/contexto**, agrupando canais relacionados:
   - 🚀 Lançamentos de produto (`#ob-lanzamientos-producto`, `#soporte-lanzamientos-producto`, `#csm-lanzamientos-produto`, etc.)
   - 🔧 Suporte & Incidentes (`#soporte-interno`, `#soporte-desarrollo`, etc.)
   - 👥 Times internos (e.g. `#co-team`, `#bdrs-sharks`, `#comercial-brasil`, etc.)
   - 📊 Data & Analytics (`#data`, `#alertas-data-*`, `#metabase-act`, etc.)
   - 💼 Vendas / BDRs / Comercial (`#bdrs-*`, `#comercial-*`, `#facturacion`, etc.)
   - 🤖 Produto / AI (`#churnsales`, `#live-dev-status`, etc.)
   - 💬 Mensagens diretas relevantes recebidas por Gustavo
   - 📌 Outros canais com atividade relevante

4. **Para cada grupo**, resuma:
   - Quem enviou e o que foi discutido (seja específico, cite nomes e decisões)
   - Incidentes ou problemas reportados e seu status
   - Decisões tomadas, próximos passos acordados
   - Métricas ou números mencionados (chamadas feitas, candidatos avaliados, etc.)

5. **Formate o resumo final** com emojis e seções claras. Use markdown do Slack (negrito com `*texto*`, itálico com `_texto_`, listas com `•`). Inclua no rodapé: `_Resumo gerado automaticamente — $DATA_ONTEM_`

6. **Envie o resumo** usando `slack_send_message` para o canal `D0AL9872JHW` (DM do Gustavo).

## Formato do resumo

```
:clipboard: *Resumo do Slack — DD de mês de AAAA*

:rocket: *Lançamentos de Produto*
• ...

:hammer_and_wrench: *Suporte & Incidentes*
• ...

:busts_in_silhouette: *Times Internos*
• ...

:bar_chart: *Data & Analytics*
• ...

:telephone_receiver: *Vendas / BDRs*
• ...

:robot_face: *Produto / AI*
• ...

:speech_balloon: *DMs Relevantes*
• ...

_Resumo gerado automaticamente — DD/MM/AAAA_
```

Se não houver atividade em alguma seção, omita-a do resumo.
