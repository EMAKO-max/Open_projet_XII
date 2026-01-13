import pandas as pd
import pytest
import psycopg2

class TestSportActivities:

    @pytest.fixture(autouse=True)
    def setup_data(self):
        """
        Charge les données depuis PostgreSQL et le fichier RH Excel, puis fusionne les deux.
        """
        # 🔹 Connexion PostgreSQL
        conn = psycopg2.connect(
            host="postgres",      # nom du service dans docker-compose
            port=5432,
            user="user",
            password="pwd",
            dbname="sportdb"
        )

        # 🔹 Lecture des activités sportives depuis PostgreSQL
        query_sports = "SELECT * FROM activites_sportives;"  # adapter si nécessaire
        self.df_sports = pd.read_sql(query_sports, conn)

        # 🔹 Lecture des données RH depuis Excel
        self.df_rh = pd.read_excel("RH_Sportiveee.xlsx")

        # 🔹 Fusion sur ID salarié
        self.df_merged = pd.merge(
            self.df_sports,
            self.df_rh,
            left_on="id_salarie",
            right_on="ID salarié",
            how="left"
        )

    def test_distance_positive(self):
        """Vérifie que toutes les distances non nulles sont positives"""
        mask = self.df_merged["distance_m"].notna()
        assert (self.df_merged.loc[mask, "distance_m"] > 0).all()

    def test_date_debut_after_embauche(self):
        """Vérifie que la date de début des activités est après la date d'embauche"""
        mask = self.df_merged["Date d'embauche"].notna() & self.df_merged["date_debut"].notna()
        assert (self.df_merged.loc[mask, "date_debut"] >= self.df_merged.loc[mask, "Date d'embauche"]).all()
