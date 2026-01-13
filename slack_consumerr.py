from kafka import KafkaConsumer, TopicPartition
import json
import requests
from datetime import datetime

# 🔹 Ton webhook Slack
SLACK_WEBHOOK_URL = ""

# 🔹 Topic Redpanda / Debezium
TOPIC = "dbz.public.activites_sportives"
BOOTSTRAP_SERVERS = ["redpanda:9092"]

# 🔹 Fonction pour formater le message Slack
def format_message(event):
    data = event.get("after", {})
    emp_id = data.get("id_salarie", "un salarié")
    sport = data.get("type_sport", "activité sportive")
    distance = data.get("distance_m")
    start = data.get("date_debut")
    comment = data.get("commentaire")

    if start:
        start_dt = datetime.fromtimestamp(start / 1_000_000).strftime("%Y-%m-%d %H:%M")
    else:
        start_dt = "date inconnue"

    text = f"🏅 Activité détectée — salarié {emp_id}\n"
    text += f"• **{sport}** le {start_dt}"
    if distance:
        text += f" — {round(distance / 1000, 1)} km"
    if comment:
        text += f'\n💬 "{comment}"'
    text += "\n🔥 Bravo pour cette séance !"

    return text

# 🔹 Fonction pour envoyer le message sur Slack
def send_to_slack(text):
    try:
        resp = requests.post(SLACK_WEBHOOK_URL, json={"text": text})
        if resp.status_code != 200:
            print(f"⚠️ Erreur Slack : {resp.status_code} {resp.text}")
    except Exception as e:
        print("⚠️ Exception lors de l'envoi Slack :", e)

# 🔹 Consumer Kafka / Redpanda
consumer = KafkaConsumer(
    bootstrap_servers=BOOTSTRAP_SERVERS,
    value_deserializer=lambda m: json.loads(m.decode("utf-8")),
    enable_auto_commit=True,
    group_id="slack-sport-consumer"
)

# 🔹 Déterminer la dernière partition et offset
partitions = consumer.partitions_for_topic(TOPIC)
if not partitions:
    raise Exception(f"Aucune partition trouvée pour le topic {TOPIC}")

# On lit uniquement les 5 derniers messages
for p in partitions:
    tp = TopicPartition(TOPIC, p)
    consumer.assign([tp])
    low, high = consumer.end_offsets([tp])[tp], consumer.beginning_offsets([tp])[tp]
    start_offset = max(high - 5, 0)
    consumer.seek(tp, start_offset)

print("🚀 Envoi des 5 derniers messages initiaux...")

# 🔹 Envoyer les 5 derniers messages existants
initial_sent = 0
INITIAL_LIMIT = 5

for msg in consumer:
    event = msg.value.get("payload", {})
    if not event:
        continue

    if initial_sent < INITIAL_LIMIT:
        message = format_message(event)
        send_to_slack(message)
        print("➡️ Message Slack envoyé (init) :", message)
        initial_sent += 1
        continue

    # 🔹 Ensuite, envoyer seulement les nouveaux événements
    op_type = event.get("op")
    if op_type == "c":  # Créations seulement
        message = format_message(event)
        send_to_slack(message)
        print("➡️ Message Slack envoyé (nouveau) :", message)
