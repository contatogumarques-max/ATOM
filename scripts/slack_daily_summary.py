"""
Resumo diário do Slack: busca mensagens do dia anterior em todos os canais
configurados, gera um resumo com Claude e envia para o canal destino.

Variáveis de ambiente obrigatórias:
  SLACK_BOT_TOKEN        - Token do bot Slack (xoxb-...)
  SLACK_SUMMARY_CHANNEL  - ID do canal (ou DM) onde o resumo será postado (ex: C0123456789)

Variáveis de ambiente opcionais:
  SLACK_CHANNELS         - IDs dos canais a monitorar, separados por vírgula (ex: C111,C222)
                           Se vazio, busca todos os canais públicos do workspace.
  ANTHROPIC_API_KEY      - Chave da API Anthropic (obrigatória via env ou secrets)
"""

import os
import sys
from datetime import datetime, timedelta, timezone
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
import anthropic


def get_yesterday_range():
    # Intervalo em UTC para "ontem" no horário de Brasília (UTC-3)
    now = datetime.now(timezone.utc)
    brt_offset = timedelta(hours=3)
    yesterday_brt = (now - brt_offset).date() - timedelta(days=1)
    start = datetime(yesterday_brt.year, yesterday_brt.month, yesterday_brt.day,
                     0, 0, 0, tzinfo=timezone.utc) + brt_offset
    end = start + timedelta(days=1) - timedelta(seconds=1)
    return start.timestamp(), end.timestamp(), yesterday_brt.strftime("%d/%m/%Y")


def resolve_user_names(client, messages):
    cache = {}
    for msg in messages:
        uid = msg.get("user")
        if uid and uid not in cache:
            try:
                info = client.users_info(user=uid)
                user = info["user"]
                cache[uid] = user.get("real_name") or user.get("name", uid)
            except SlackApiError:
                cache[uid] = uid
        if uid:
            msg["_user_name"] = cache.get(uid, uid)
    return messages


def fetch_channel_messages(client, channel_id, oldest, latest):
    messages = []
    cursor = None
    while True:
        resp = client.conversations_history(
            channel=channel_id,
            oldest=str(oldest),
            latest=str(latest),
            limit=200,
            cursor=cursor,
        )
        messages.extend(resp.get("messages", []))
        if not resp.get("has_more"):
            break
        cursor = resp["response_metadata"]["next_cursor"]
    return messages


def list_all_public_channels(client):
    channels = []
    cursor = None
    while True:
        resp = client.conversations_list(
            types="public_channel",
            exclude_archived=True,
            limit=200,
            cursor=cursor,
        )
        channels.extend(resp.get("channels", []))
        if not resp.get("response_metadata", {}).get("next_cursor"):
            break
        cursor = resp["response_metadata"]["next_cursor"]
    return channels


def fetch_all_channels(client, channel_ids, oldest, latest):
    data = {}

    if channel_ids:
        channels = []
        for cid in channel_ids:
            try:
                info = client.conversations_info(channel=cid)
                channels.append(info["channel"])
            except SlackApiError as e:
                print(f"  [aviso] Não foi possível acessar canal {cid}: {e.response['error']}")
    else:
        channels = list_all_public_channels(client)

    for ch in channels:
        cid = ch["id"]
        name = ch.get("name", cid)
        try:
            msgs = fetch_channel_messages(client, cid, oldest, latest)
            if msgs:
                msgs = resolve_user_names(client, msgs)
                data[name] = msgs
                print(f"  #{name}: {len(msgs)} mensagens")
        except SlackApiError as e:
            err = e.response["error"]
            if err != "not_in_channel":
                print(f"  [aviso] Erro em #{name}: {err}")

    return data


def format_for_prompt(data_by_channel):
    lines = []
    for channel, msgs in data_by_channel.items():
        lines.append(f"\n### Canal: #{channel} ({len(msgs)} mensagens)")
        for msg in msgs[:60]:  # limita por canal para não estourar o contexto
            user = msg.get("_user_name", "?")
            text = msg.get("text", "").replace("\n", " ")[:300]
            ts = datetime.fromtimestamp(float(msg.get("ts", 0)), tz=timezone.utc)
            lines.append(f"  [{ts.strftime('%H:%M')}] {user}: {text}")
    return "\n".join(lines)


def generate_summary(data_by_channel, date_str):
    total = sum(len(m) for m in data_by_channel.values())
    formatted = format_for_prompt(data_by_channel)

    prompt = f"""Você é um assistente executivo. Abaixo estão as mensagens do Slack do dia {date_str} ({total} mensagens em {len(data_by_channel)} canais).

{formatted}

Gere um resumo executivo em português com:
1. **Destaques do dia** — principais assuntos discutidos por canal
2. **Decisões tomadas** — qualquer decisão ou alinhamento registrado
3. **Itens de ação** — tarefas mencionadas ou atribuídas
4. **Avisos / urgências** — alertas, bloqueios ou problemas levantados

Seja objetivo e direto. Não invente informações que não estejam nas mensagens."""

    client = anthropic.Anthropic()
    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def post_summary(client, channel_id, summary, date_str):
    header = f":memo: *Resumo do Slack — {date_str}*\n\n"
    client.chat_postMessage(
        channel=channel_id,
        text=header + summary,
        mrkdwn=True,
    )


def main():
    token = os.environ.get("SLACK_BOT_TOKEN")
    summary_channel = os.environ.get("SLACK_SUMMARY_CHANNEL")

    if not token or not summary_channel:
        print("Erro: SLACK_BOT_TOKEN e SLACK_SUMMARY_CHANNEL são obrigatórios.")
        sys.exit(1)

    channels_env = os.environ.get("SLACK_CHANNELS", "")
    channel_ids = [c.strip() for c in channels_env.split(",") if c.strip()]

    oldest, latest, date_str = get_yesterday_range()
    slack = WebClient(token=token)

    print(f"Buscando mensagens de {date_str}...")
    data = fetch_all_channels(slack, channel_ids, oldest, latest)

    if not data:
        slack.chat_postMessage(
            channel=summary_channel,
            text=f":memo: *Resumo do Slack — {date_str}*\n\nNenhuma mensagem encontrada para ontem.",
        )
        print("Nenhuma mensagem encontrada.")
        return

    total = sum(len(m) for m in data.values())
    print(f"Gerando resumo de {total} mensagens em {len(data)} canais...")
    summary = generate_summary(data, date_str)

    print(f"Enviando resumo para o canal {summary_channel}...")
    post_summary(slack, summary_channel, summary, date_str)
    print("Resumo enviado com sucesso!")


if __name__ == "__main__":
    main()
