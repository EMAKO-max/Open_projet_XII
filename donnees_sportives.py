import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import psycopg2
from psycopg2.extras import execute_values

# Charger le fichier RH nettoyé
df_rh = pd.read_excel('RH_Sportiveee.xlsx')

# Initialiser la liste pour stocker les activités
activites = []

types_sans_distance = ['Tennis', 'Badminton', 'Escalade', 'Voile', 'Tennis de table', 
                       'Football', 'Natation', 'Judo', 'Basketball', 'Rugby', 'Boxe']

debut_periode = datetime(2024, 12, 1)
id_activite = 1

for _, row in df_rh.iterrows():
    id_salarie = row['ID salarié']
    date_embauche = row["Date d'embauche"]

    # Ne pas générer avant la date d'embauche
    start_date = max(debut_periode, date_embauche)

    # Déterminer le type de sport
    if pd.notna(row["Pratique d'un sport"]):
        type_sport = row["Pratique d'un sport"]
    else:
        type_sport = row['Moyen de déplacement']

    # --- 🔹 CORRIGÉ : 1 à 2 activités par semaine pour MS / Vélo / Trottinette ---
    if type_sport in ['Marche/running', 'Vélo/Trottinette/Autres']:

        if type_sport == 'Marche/running':
            options = ['Marche', 'running']
        else:
            options = ['Vélo', 'Trottinette', 'Autres']

        current_date = start_date

        while current_date <= datetime.today():

            # Générer entre 1 et 2 sessions dans la semaine
            n_sessions = random.randint(1, 2)

            for _ in range(n_sessions):
                # Jour aléatoire dans la semaine
                day_offset = random.randint(0, 6)
                session_date = current_date + timedelta(days=day_offset)

                if session_date > datetime.today():
                    continue

                choix = random.choice(options)

                distance = None
                if choix not in types_sans_distance:
                    distance = random.randint(1000, 15000)

                temps_sec = random.randint(600, 7200)
                fin_date = session_date + timedelta(seconds=temps_sec)
                commentaire = f"Session {choix} du {session_date.date()}"

                activites.append([
                    id_activite, id_salarie, session_date,
                    choix, distance, fin_date, commentaire
                ])
                id_activite += 1

            # Passer à la semaine suivante
            current_date += timedelta(days=7)

    # --- 🔹 AUTRES SPORTS : 1 à 2 sessions par mois (inchangé) ---
    else:
        current_date = start_date
        while current_date <= datetime.today():
            n_sessions = random.randint(1, 2)
            for _ in range(n_sessions):
                distance = None
                if type_sport not in types_sans_distance:
                    distance = random.randint(1000, 25000)

                temps_sec = random.randint(600, 7200)
                fin_date = current_date + timedelta(seconds=temps_sec)
                commentaire = f"Session {type_sport} du {current_date.date()}"

                activites.append([
                    id_activite, id_salarie, current_date,
                    type_sport, distance, fin_date, commentaire
                ])
                id_activite += 1

            current_date += timedelta(days=30)

# Créer le DataFrame final
df_activites = pd.DataFrame(
    activites,
    columns=['id', 'id_salarie', 'date_debut', 'type_sport', 'distance_m', 'date_fin', 'commentaire']
)

# Connexion à PostgreSQL
conn = psycopg2.connect(
    host="postgres",
    port=5432,
    database="sportdb",
    user="user",
    password="pwd"
)
cur = conn.cursor()

# Création de la table si elle n'existe pas
cur.execute("""
CREATE TABLE IF NOT EXISTS activites_sportives (
    id INT PRIMARY KEY,
    id_salarie INT,
    date_debut TIMESTAMP,
    type_sport VARCHAR(50),
    distance_m INT,
    date_fin TIMESTAMP,
    commentaire VARCHAR(100)
)
""")
conn.commit()

# Préparer les données pour psycopg2
records_list = [
    (
        int(row['id']),
        int(row['id_salarie']),
        row['date_debut'],
        row['type_sport'],
        int(row['distance_m']) if pd.notna(row['distance_m']) else None,
        row['date_fin'],
        row['commentaire']
    )
    for _, row in df_activites.iterrows()
]

# Insertion des données
execute_values(
    cur,
    "INSERT INTO activites_sportives (id, id_salarie, date_debut, type_sport, distance_m, date_fin, commentaire) VALUES %s",
    records_list
)
conn.commit()

cur.close()
conn.close()

print("Toutes les activités ont été insérées dans PostgreSQL avec succès !")
