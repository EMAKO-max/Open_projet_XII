# Image Python légère
FROM python:3.11-slim

# Dossier de travail dans le conteneur
WORKDIR /app

# Installer les dépendances système nécessaires à psycopg2
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copier les dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le script et les données
COPY donnees_sportives.py .
COPY RH_Sportiveee.xlsx .

# Commande exécutée au démarrage du conteneur
CMD ["python", "donnees_sportives.py"]
