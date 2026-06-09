#!/usr/bin/env python3
"""
Busca todas as mensagens do Slack do dia anterior, resume com Claude e envia
um DM para o usuário configurado em SLACK_RECIPIENT_USER_ID.
"""

import os
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import anthropic
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

SLACK_TOKEN = os.environ["SLACK_BOT_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
RECIPIENT_USER_ID = os.environ.get("SLACK_RECIPIENT_USER_ID", "U0AKBH5SL3F")

BRT = ZoneInfo("America/Sao_Paulo")
MAX_MESSAGES_PER_CHANNEL = 200
MAX_CHANNELS = 60


def get_yesterday_window():
    now = datetime.now(BRT)
    yesterday = (now - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    end = yesterday.replace(hour=23, minute=59, second=59)
    return yesterday.timestamp(), end.timestamp(), yesterday.strftime("%d/%m/%Y")


def fetch_channels(client):
    channels = []
    cursor = None
    while True:
        resp = client.conversations_list(
            types="public_channel,private_channel",
            exclude_archived=True,
            limit=200,
            cursor=cursor,
        )
        for ch in resp["channels"]:
            if ch.get("is_member"):
                channels.append({"id": ch["id"], "name": ch["name"]})
        cursor = resp.get("response_metadata", {}).get("next_cursor")
        if not cursor:
            break
        if len(channels) >= MAX_CHANNELS:
            break
    return channels


def fetch_messages(client, channel_id, oldest, latest):
    messages = []
    cursor = None
    while True:
        try:
            resp = client.conversations_history(
                channel=channel_id,
                oldest=str(oldest),
                latest=str(latest),
                limit=100,
                cursor=cursor,
                inclusive=True,
            )
        except SlackApiError as e:
            if e.response["error"] in ("not_in_channel", "channel_not_found"):
                return []
            raise
        messages.extend(resp.get("messages", []))
        cursor = resp.get("response_metadata", {}).get("next_cursor")
        if not cursor or len(messages) >= MAX_MESSAGES_PER_CHANNEL:
            break
    return messages[:MAX_MESSAGES_PER_CHANNEL]


def resolve_users(client, user_ids):
    mapping = {}
    for uid in set(user_ids):
        if not uid:
            continue
        try:
            info = client.users_info(user=uid)
            profile = info["user"].get("profile", {})
            name = profile.get("display_name") or profile.get("real_name") or uid
            mapping[uid] = name
        except SlackApiError:
            mapping[uid] = uid
    return mapping


def build_channel_text(channel_name, messages, user_map):
    lines = [f"Canal: #{channel_name}"]
    for m in reversed(messages):  # cronológico
        uid = m.get("user", "bot")
        name = user_map.get(uid, uid)
        text = m.get("text", "").replace("\n", " ").strip()
        if text:
            lines.append(f"  {name}: {text[:300]}")
    return "\n".join(lines)


def summarize(date_str, channels_text):
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    prompt = f"""Você é um assistente que resume atividades do Slack para um gestor.

Abaixo estão todas as mensagens do dia {date_str} organizadas por canal.
Gere um resumo executivo em português, formatado para Slack (use *negrito*, listas com •).

Estrutura obrigatória:
1. Cabeçalho: "*Resumo do Slack – {date_str}*"
2. "*Destaques*" – até 5 pontos mais importantes do dia (decisões, problemas, conquistas)
3. "*Por Canal*" – para cada canal ativo, 1-3 linhas resumindo o que aconteceu
4. "*Ações Pendentes*" – itens que parecem exigir follow-up (se houver)

Seja objetivo. Se um canal teve pouca atividade, mencione brevemente.

--- MENSAGENS ---
{channels_text}
"""
    message = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def send_dm(client, user_id, text):
    dm = client.conversations_open(users=[user_id])
    channel_id = dm["channel"]["id"]
    client.chat_postMessage(channel=channel_id, text=text, mrkdwn=True)


def main():
    slack = WebClient(token=SLACK_TOKEN)
    oldest, latest, date_str = get_yesterday_window()

    print(f"Buscando mensagens de {date_str}...")
    channels = fetch_channels(slack)
    print(f"{len(channels)} canais encontrados.")

    all_user_ids = set()
    channel_messages = {}

    for ch in channels:
        msgs = fetch_messages(slack, ch["id"], oldest, latest)
        if msgs:
            channel_messages[ch["name"]] = msgs
            for m in msgs:
                if m.get("user"):
                    all_user_ids.add(m["user"])

    if not channel_messages:
        print("Nenhuma mensagem encontrada ontem. Nada a enviar.")
        return

    print(f"{len(channel_messages)} canais com atividade. Resolvendo usuários...")
    user_map = resolve_users(slack, all_user_ids)

    sections = []
    total_msgs = 0
    for ch_name, msgs in sorted(channel_messages.items()):
        total_msgs += len(msgs)
        sections.append(build_channel_text(ch_name, msgs, user_map))

    channels_text = f"Total: {total_msgs} mensagens em {len(channel_messages)} canais\n\n"
    channels_text += "\n\n".join(sections)

    print("Gerando resumo com Claude...")
    summary = summarize(date_str, channels_text)

    print("Enviando DM...")
    send_dm(slack, RECIPIENT_USER_ID, summary)
    print("Resumo enviado com sucesso.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERRO: {e}", file=sys.stderr)
        sys.exit(1)
