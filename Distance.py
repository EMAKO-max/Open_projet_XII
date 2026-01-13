# ------------------------------
# SCRIPT COMPLET - DISTANCES DOMICILE ↔ ENTREPRISE
# ------------------------------

import pandas as pd
import googlemaps

# 🔑 Ta clé API Google (Distance Matrix + Geocoding)
API_KEY = "AIzaSyAh_1XbEYj-9G0RJevETyyo5QMHW9yI7XM"
gmaps = googlemaps.Client(key=API_KEY)

# 📥 Lecture du fichier RH
df = pd.read_excel("RH_Sportiveee.xlsx")

# 🔎 Filtrer uniquement les modes de déplacement pertinents
modes = ["Marche/running", "Vélo/Trottinette/Autres"]
df_filtered = df[df["Moyen de déplacement"].isin(modes)].copy()

# 🏢 Adresse de l'entreprise
company_address = "1362 Av. des Platanes, 34970 Lattes"

# 🌍 Géocodage de l'entreprise
def geocode_address(addr):
    result = gmaps.geocode(addr)
    if result:
        loc = result[0]["geometry"]["location"]
        return loc["lat"], loc["lng"]
    return None, None

company_lat, company_lng = geocode_address(company_address)

# 🌍 Géocodage des salariés
df_filtered["lat"], df_filtered["lng"] = zip(*df_filtered["Adresse du domicile"].map(geocode_address))

# 🚗 Calcul de la distance domicile ↔ entreprise
def get_distance(lat, lng, mode):
    if pd.isna(lat) or pd.isna(lng):
        return None
    # Adapter le mode pour l'API
    api_mode = "walking" if mode == "Marche/running" else "bicycling"
    result = gmaps.distance_matrix(
        origins=f"{lat},{lng}",
        destinations=f"{company_lat},{company_lng}",
        mode=api_mode
    )
    distance_m = result["rows"][0]["elements"][0]["distance"]["value"]
    return distance_m / 1000  # km

df_filtered["distance_DO_En"] = df_filtered.apply(
    lambda x: get_distance(x["lat"], x["lng"], x["Moyen de déplacement"]), axis=1
)

# ⚠️ Détection des incohérences
def check_distance(row):
    if row["Moyen de déplacement"] == "Marche/running" and row["distance_DO_En"] > 15:
        return True
    elif row["Moyen de déplacement"] == "Vélo/Trottinette/Autres" and row["distance_DO_En"] > 25:
        return True
    return False

df_filtered["erreur"] = df_filtered.apply(check_distance, axis=1)
df_errors = df_filtered[df_filtered["erreur"]]

# 💾 Export des fichiers
df_filtered.to_excel("RH_distance.xlsx", index=False)
df_errors.to_excel("RH_erreurs.xlsx", index=False)

print("✅ Fichiers générés : RH_distance.xlsx et RH_erreurs.xlsx")