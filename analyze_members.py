import re
import random
from collections import defaultdict
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

openai_client = OpenAI(api_key=os.getenv("OPEN_AI_KEY"))


def parse_whatsapp(filepath: str) -> dict[str, list[str]]:
    """Parse WhatsApp export format: DD/MM/YYYY HH:MM - Username: Message"""
    messages_by_user = defaultdict(list)
    pattern = r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2} - (.+?): (.+)$"

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            match = re.match(pattern, line.strip())
            if match:
                user, message = match.groups()
                if message not in ["<Mídia oculta>"] and "arquivo anexado" not in message:
                    if user.startswith("+"):
                        continue  # Skip unknown phone numbers
                    messages_by_user[user].append(message)

    return dict(messages_by_user)


def parse_discord(filepath: str) -> dict[str, list[str]]:
    """Parse Discord export format."""
    messages_by_user = defaultdict(list)

    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    current_user = None

    for line in lines:
        timestamp_match = re.match(r"\[(\d{1,2}/\d{1,2}/\d{4} \d{1,2}:\d{2} [AP]M)\] (.+)", line)
        if timestamp_match:
            current_user = timestamp_match.group(2).strip()
        elif current_user and line.strip():
            text = line.strip()
            if not any(skip in text for skip in ["{Embed}", "{Attachments}", "http", "Joined the server", "Pinned a message"]):
                messages_by_user[current_user].append(text)

    return dict(messages_by_user)


def analyze_member(name: str, messages: list[str], sample_size: int = 150) -> str:
    """Analyze a member using a sample of their messages."""
    if len(messages) > sample_size:
        sample = random.sample(messages, sample_size)
    else:
        sample = messages

    messages_text = "\n".join(f"- {m}" for m in sample)

    prompt = f"""Analise as seguintes mensagens de "{name}" de um grupo de amigos no Discord/WhatsApp.

Baseado APENAS nestas mensagens, descreva:
1. Personalidade e traços de caráter
2. Interesses e hobbies aparentes
3. Estilo de comunicação (formal/informal, usa gírias, emojis, etc.)
4. Papel no grupo (líder, comediante, mediador, lurker, provocador, etc.)
5. Observações interessantes ou padrões únicos

Seja específico e cite exemplos das mensagens quando relevante. Responda em português.

Amostra de {len(sample)} mensagens de {name} (de {len(messages)} totais):
{messages_text}"""

    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=800,
    )

    # Show cost
    if response.usage:
        input_cost = response.usage.prompt_tokens * (0.15 / 1_000_000)
        output_cost = response.usage.completion_tokens * (0.60 / 1_000_000)
        print(f"\n[Cost: ${input_cost + output_cost:.4f}]")

    return response.choices[0].message.content or "Análise não disponível"


def main():
    print("Parsing WhatsApp...")
    wpp_messages = parse_whatsapp("Conversa do WhatsApp com Lar dos iluminados.txt")
    print(f"  Found {sum(len(m) for m in wpp_messages.values())} messages from {len(wpp_messages)} users")

    print("Parsing Discord...")
    discord_messages = parse_discord("LAR DOS ILUMINADOS - Canais de Texto - geral [728291565469958217].txt")
    print(f"  Found {sum(len(m) for m in discord_messages.values())} messages from {len(discord_messages)} users")

    # Merge by lowercase name
    all_messages: dict[str, list[str]] = defaultdict(list)
    name_map: dict[str, str] = {}  # lowercase -> display name

    for user, msgs in wpp_messages.items():
        key = user.lower()
        name_map[key] = user
        all_messages[key].extend(msgs)

    for user, msgs in discord_messages.items():
        key = user.lower()
        if key not in name_map:
            name_map[key] = user
        all_messages[key].extend(msgs)

    # Sort by message count
    sorted_users = sorted(all_messages.items(), key=lambda x: len(x[1]), reverse=True)

    print("\n" + "=" * 50)
    print("MEMBERS BY MESSAGE COUNT")
    print("=" * 50)

    for i, (key, msgs) in enumerate(sorted_users, 1):
        print(f"{i:2}. {name_map[key]}: {len(msgs)} messages")

    print("\n" + "=" * 50)

    while True:
        choice = input("\nEnter member number to analyze (or 'q' to quit): ").strip()

        if choice.lower() == "q":
            break

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(sorted_users):
                key, msgs = sorted_users[idx]
                name = name_map[key]

                if len(msgs) < 10:
                    print(f"Not enough messages to analyze {name}")
                    continue

                print(f"\nAnalyzing {name} ({len(msgs)} messages)...")
                print("-" * 50)
                analysis = analyze_member(name, msgs)
                print(analysis)
            else:
                print("Invalid number")
        except ValueError:
            print("Enter a number or 'q'")


if __name__ == "__main__":
    main()
