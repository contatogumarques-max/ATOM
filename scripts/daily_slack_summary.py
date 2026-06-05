#!/usr/bin/env python3
"""Resumo diário do Slack — lê todos os canais do dia anterior e envia DM via Claude."""

import os
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import anthropic
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
RECIPIENT_USER_ID = "U0AKBH5SL3F"
TIMEZONE = ZoneInfo("America/Sao_Paulo")


def get_target_timestamps():
    date_override = os.environ.get("DATE_OVERRIDE", "").strip()
    if date_override:
        target = datetime.strptime(date_override, "%Y-%m-%d").replace(tzinfo=TIMEZONE)
    else:
        target = datetime.now(TIMEZONE) - timedelta(days=1)

    start = target.replace(hour=0, minute=0, second=0, microsecond=0)
    end = target.replace(hour=23, minute=59, second=59, microsecond=999999)
    return str(start.timestamp()), str(end.timestamp()), target.strftime("%d/%m/%Y")


def list_channels(client):
    channels = []
    cursor = None
    while True:
        resp = client.conversations_list(
            types="public_channel,private_channel",
            limit=200,
            cursor=cursor,
            exclude_archived=True,
        )
        channels.extend(resp["channels"])
        cursor = resp.get("response_metadata", {}).get("next_cursor")
        if not cursor:
            break
    return channels


def fetch_messages(client, channel_id, oldest, latest):
    messages = []
    cursor = None
    while True:
        try:
            resp = client.conversations_history(
                channel=channel_id,
                oldest=oldest,
                latest=latest,
                limit=200,
                cursor=cursor,
            )
        except SlackApiError as e:
            if e.response["error"] in ("not_in_channel", "channel_not_found", "missing_scope"):
                return []
            raise
        messages.extend(resp["messages"])
        cursor = resp.get("response_metadata", {}).get("next_cursor")
        if not cursor or not resp.get("has_more"):
            break
    return [m for m in messages if m.get("type") == "message" and m.get("user") and not m.get("bot_id")]


def resolve_users(client, user_ids):
    mapping = {}
    for uid in user_ids:
        try:
            info = client.users_info(user=uid)
            u = info["user"]
            mapping[uid] = u.get("real_name") or u.get("name") or uid
        except SlackApiError:
            mapping[uid] = uid
    return mapping


def build_content(channels_data):
    lines = []
    for ch_name, msgs in channels_data.items():
        lines.append(f"\n## Canal: #{ch_name} ({len(msgs)} mensagens)")
        for msg in msgs[:60]:
            user = msg.get("_user_name", "?")
            text = (msg.get("text") or "").strip()
            if text:
                text = text[:300] + "..." if len(text) > 300 else text
                lines.append(f"- {user}: {text}")
    return "\n".join(lines)


def generate_summary(content, date_str):
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    prompt = f"""Você é um assistente que gera resumos diários do Slack para a equipe ATOM (recrutamento/RH).

Abaixo estão todas as mensagens do Slack do dia {date_str}. Gere um resumo executivo em português, estruturado assim:

**:star: Destaques do Dia**
Os 3-5 assuntos mais importantes discutidos.

**:speech_balloon: Por Canal**
Um parágrafo conciso por canal com atividade relevante. Omita canais sem atividade significativa.

**:white_check_mark: Ações & Decisões**
Decisões tomadas ou tarefas mencionadas.

**:warning: Pontos de Atenção**
Qualquer coisa urgente ou que precisa de follow-up.

Seja direto e objetivo. Priorize informação acionável.

---
MENSAGENS DE {date_str}:
{content}
---"""

    msg = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )
    return msg.content[0].text


def send_dm(client, user_id, summary, date_str):
    resp = client.conversations_open(users=user_id)
    channel = resp["channel"]["id"]
    header = f":newspaper: *Resumo do Slack — {date_str}*\n\n"
    full = header + summary

    if len(full) <= 3900:
        client.chat_postMessage(channel=channel, text=full)
    else:
        client.chat_postMessage(channel=channel, text=header)
        for i in range(0, len(summary), 3800):
            client.chat_postMessage(channel=channel, text=summary[i : i + 3800])


def main():
    slack = WebClient(token=SLACK_BOT_TOKEN)
    oldest, latest, date_str = get_target_timestamps()

    print(f"Buscando mensagens de {date_str}...")
    channels = list_channels(slack)
    print(f"{len(channels)} canais encontrados")

    channels_data = {}
    all_users = set()

    for ch in channels:
        msgs = fetch_messages(slack, ch["id"], oldest, latest)
        if msgs:
            channels_data[ch["name"]] = msgs
            for m in msgs:
                if m.get("user"):
                    all_users.add(m["user"])

    if not channels_data:
        print("Nenhuma mensagem encontrada.")
        send_dm(slack, RECIPIENT_USER_ID, "Nenhuma atividade registrada nos canais ontem.", date_str)
        return

    user_map = resolve_users(slack, all_users)
    for msgs in channels_data.values():
        for m in msgs:
            m["_user_name"] = user_map.get(m.get("user", ""), "?")

    total = sum(len(v) for v in channels_data.values())
    print(f"{total} mensagens em {len(channels_data)} canais ativos")

    content = build_content(channels_data)
    print("Gerando resumo com Claude...")
    summary = generate_summary(content, date_str)

    print("Enviando DM...")
    send_dm(slack, RECIPIENT_USER_ID, summary, date_str)
    print("Resumo enviado!")


if __name__ == "__main__":
    main()
