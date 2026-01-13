                                                      POC Avantages Sportifs – Sport Data Solution

                                                      
1. Contexte du projet

Sport Data Solution est une start-up avec des fondateurs sont passionnés de sport.
Un co-fondateur souhaite intégrer davantage l’activité physique dans la culture de l’entreprise, en récompensant les salariés qui pratiquent régulièrement un sport.

Le POC a pour objectif de :

                      - Tester la faisabilité technique de la solution.

                      - Identifier les données à collecter pour évaluer l’activité physique des salariés.

                      - Calculer l’impact financier pour l’entreprise des avantages proposés.

Avantages envisagés pour les salariés :

                      - Prime sportive : 5% du salaire annuel brut pour les salariés venant au bureau en pratiquant une activité physique (vélo, trottinette, course à pied, marche, etc.).

                      - 5 journées “bien-être” par an : pour les salariés pratiquant régulièrement une activité physique en dehors du travail (au moins 15 activités déclarées dans l’année).

Chaque activité physique doit générer un message automatique sur Slack pour encourager l’émulation entre salariés.

2. Vérifications des informations déclarées par les employés (calcul de distance entre le lieu de domicile de chaque employé et l'adresse de l'entreprise).

   - Créer et activer les deux API suivantes sur le cloud GCP: l’API Google Maps pour convertir les adresses en latitude/longitude et Distance Matrix API
   - Créer un dossier contenant le fichier excel RH_Sportivee.xlsx, le fichier-script  Distance.py
   - Créer un evn dans ce dossier et installer les dépendances: ! pip install pandas openpyxl googlemaps
   - Exécuter les fichier Distance.py: python Distance.py ou py Distance.py
   - En sortie tu aura deux fichiers excel (un dont les déclarations sont exactes et son contaire).

3. Pipeline CDC temps réel avec Redpanda, Debezium, PostgreSQL, Spark et Python.

- Notification en temps réel sur slack: Un script Python indépendant se connectera directement à Redpanda, récupérera les événements dès qu'une nouvelle activité sportive sera créée, et déclenchera immédiatement une alerte (envoie un envoi vers Slack). Ce mécanisme garantit une connaissance quotidienne  des activités physiques des uns et des autres.
- Préparation du pipeline pour évaluation des KPI : Spark Streaming consommera les événements envoyés dans Redpanda par Debezium, appliquera des transformations adaptées et sauvegardera ces données dans un format optimisé (Delta). Ce stockage facilitera par la suite les analyses avancées nécessaires, en d'autre terme, il sera joint (analyse spark streaming) au fichier RH initial pour générer un fichier final nécessaire pour l'évaluation des KPI via Power BI. 

![Architecture du pipeline](Architecture.png)

4. Prerequisites
Docker et Docker Compose installés.

5. Lancer le POC

  1. cloner le repository

  2. Démarer l'environnement Docker: docker-compose up --build.
Le conteneur simulation par l'intermediaire de l'image créée  par les fichiers donnees_spotive.py et  Dockerfile,  génère les activités sportives semblables à celles de strava pour chacun des employés et stocke les inforations dans la  table activites_sportives de la base de données sportdb  de postgresql via une connexion au conteneur postgre.

6. Check PostgreSQL and Debezium CDC.

  1. Connexion à postgresql: docker compose exec postgres psql -U user -d sportdb

  2. Contenu de la table activites_sportives: SELECT * FROM activites_sportives LIMIT 10; SELECT COUNT(*) FROM activites_sportives;

  3. Configurez Debezium pour capturer les changements depuis PostgreSQL. Lancez la commande suivante pendant que Debezium est actif :
  docker compose exec debezium curl -i -X POST -H "Content-Type: application/json" http://debezium:8083/connectors --data "{\"name\":\"activites-sportives-connector\",\"config\":{\"connector.class\":\"io.debezium.connector.postgresql.PostgresConnector\",\"plugin.name\":\"pgoutput\",\"database.hostname\":\"postgres\",\"database.port\":\"5432\",\"database.user\":\"user\",\"database.password\":\"pwd\",\"database.dbname\":\"sportdb\",\"database.server.name\":\"postgres_sport\",\"table.include.list\":\"public.activites_sportives\",\"slot.name\":\"debezium_slot\",\"publication.name\":\"debezium_publication\",\"database.history.kafka.bootstrap.servers\":\"redpanda:9092\",\"database.history.kafka.topic\":\"schema-changes.activites\",\"snapshot.mode\":\"initial\",\"topic.prefix\":\"dbz\"}}"

  Patientez quelques instants pour permettre à Debezium de générer le snapshot initial dans Redpanda.

7.Vérifiez les données dans Redpanda

Vérifiez que les topics Debezium sont créés dans Redpanda Console:
Allez dans le console Redpanda (http://localhost:8080) et vérifiez que le topic dbz.public.activites_sportives a été créé.

8. Traitement des données avec Spark Streaming
   1. Consultez les logs du conteneur Jupyter (jupyter-notebook-container) pour obtenir l'URL d'accès : docker logs -f jupyter-notebook-container, prendre la seconde URL et l'ouvrir sur votre navigateur.
   2. Lancez le script Spark de streaming :
Depuis votre notebook (spark_one.ipynb), exécutez le script Spark fourni. Celui-ci permet de :

Consommer les données temps réel depuis le topic Redpanda (dbz.public.activites_sportives).
Appliquer un schéma prédéfini pour parser les données JSON reçues.
Sauvegarder les données traitées dans une table au format Delta.

  3. Vérifiez les données sauvegardées dans la table Delta (optionnel):
Ouvrez un autre notebook et lisez les données sauvegardées dans la table Delta (read_delta.ipynb) :

  4. Jointure du fichier sauvegarder dans Delta Lake et le fichier RH initiales (ceci permet d'ajouter les colonnes nécessaires pour l'évaluation des KPI): exécuter le script: jointure.ipynb.

  5. générer un fichier excel pour la visualisation Power BI: exécuter le script con_excel.ipynb

9.  Notification automatique sur Slack des activités sportives.

    1. créer un compte et un channel sur slack, ensuite créer un incoming webhook sur slack (Slack utilise des Webhooks pour permettre aux applications externes d’envoyer des messages dans un channel). remplacer URL du webhook dans le fichier slack_consumerr.py 

    2.  messages slack.

          Créations de l’image :docker build -t slack-notifier -f Dockerfile2 .
          Démarage du conteneur et envoie de 5 messages: docker run --name slack-notifier --network "nom du reseau" slack-notifie.

  En effet, le  script Python slack_consumerr.py agit comme consumer Kafka. Il lit les événements depuis le topic et formate chaque activité sous forme de message Slack.


10. Conclusion

En suivant ces étapes, vous aurez mis en place un pipeline complet de capture et traitement temps réel de données (CDC), qui :

1. Capture les modifications PostgreSQL via Debezium et Redpanda.
2. Traite ces données en temps réel avec Spark Streaming. Stocke les données transformées dans une table Delta pour analyses ultérieures.
3. Lance un job Python indépendant qui envoi des notifications temps réel vers slack.


11. Test unitaire pytest cohérence des données.

  1. créer une image docker à l'aide des fichiers Dockerfile3 et test_unitaire.py : docker build -f Dockerfile3 -t sport-tests .
  2. Exécutions du test: docker run --rm --network open_projet_xii_redpanda_network sport-tests

Le test est effectué sur les données stockées dans postgresql.


12. Monitoring end-to-end via Prometheus et Grafana.

Pour garantir le bon fonctionnement et la fiabilité du POC, un système de monitoring a été mis en place. Il permet de suivre :

    1. La santé des conteneurs Docker (PostgreSQL, Redpanda, Debezium…)

    2. Les flux de données (volume des messages Kafka / Redpanda)

    3. La disponibilité de la base PostgreSQL

    4. Les métriques personnalisées liées aux activités sportives

  stak technique: conteneurs Grafana, prometheus, postgre_exporter, une partie du script spark_one, la console redpanda et ses métriques.




