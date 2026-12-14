# Analyse des consultations de Wikipédia avec Spark

TP Python / Apache Spark : analyser les statistiques horaires de consultation de Wikipédia en français avec l'API RDD.

Le projet couvre les quatre objectifs détaillés ci-dessous. La conformité aux consignes du cours reste à confirmer avec l'énoncé du TP.

## Objectifs

1. Compter les pages distinctes consultées.
2. Calculer le total des vues.
3. Trouver les dix articles les plus consultés.
4. Regrouper les vues selon le nombre de mots du titre.

## Données et méthode

Source : [fichiers horaires Wikimedia](https://dumps.wikimedia.org/other/pageviews/readme.html). Chaque ligne contient quatre champs séparés par des espaces : projet, titre, vues et un dernier champ non utilisé dans cette analyse.

On conserve les projets `fr` et `fr.m`. Les titres `-`, ceux contenant `:` et les lignes mal formées sont exclus. Les nombres de vues invalides ou négatifs sont ignorés. Ce filtre ne constitue pas une classification exhaustive des espaces de noms Wikipédia.

Le traitement suit cette chaîne : lecture → validation → filtre → paires `(titre, vues)` → somme par titre → quatre indicateurs. `reduceByKey` regroupe les consultations de toutes les heures et des deux plateformes. Le résultat intermédiaire est mis en cache, car il sert à plusieurs actions Spark. En cas d'égalité, le top 10 est trié par titre. Le nombre de mots correspond au nombre de segments séparés par `_`, sans analyse linguistique ni décodage des titres.

## Prérequis

- Python 3.9 ou supérieur pour le téléchargement et les tests simples.
- Docker Desktop démarré, avec Docker Compose et suffisamment de mémoire pour deux workers de 2 Go et le maître (environ 6 Go ou plus alloués à Docker).
- Espace disque disponible : les archives complètes peuvent représenter plusieurs Go par jour.

Toutes les commandes suivantes s'exécutent à la racine de ce dépôt. Python et Java nécessaires à Spark sont fournis dans l'image Docker `apache/spark:3.5.1`.

## Démarrer et vérifier avec un exemple

```bash
docker compose up -d
```

Ouvrir http://localhost:18080 et attendre que les deux workers apparaissent comme disponibles.

```bash
docker compose exec spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --conf spark.driver.host=spark-master \
  --conf spark.driver.bindAddress=0.0.0.0 \
  --executor-memory 1g --total-executor-cores 4 \
  /work/jobs/pages_fr.py \
  --input /work/examples/pageviews.txt \
  --output /work/results/demo.json

python3 tests/check_report.py
```

Le fichier fourni est **synthétique**, ce ne sont pas des statistiques réelles. Résultat attendu :

| Indicateur | Valeur |
| --- | --- |
| Pages distinctes | 3 |
| Vues totales | 31 |
| Classement | Paris : 17 ; Tour_Eiffel : 10 ; Victor_Hugo : 4 |
| Vues des titres de 1 mot | 17 |
| Vues des titres de 2 mots | 14 |

## Analyser une journée réelle

Télécharger les 24 heures de la journée choisie :

```bash
python3 telecharger.py 20261101
```

Plusieurs dates peuvent être fournies. Pour un essai limité : `python3 telecharger.py 20261101 --hours 0 1`. Une analyse de deux heures ne représente pas une journée entière. Les archives sont contrôlées par lecture gzip, puis renommées après téléchargement réussi. Relancer la même commande réutilise les archives valides et réessaie les fichiers manquants ou corrompus.

```bash
docker compose exec spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  --conf spark.driver.host=spark-master \
  --conf spark.driver.bindAddress=0.0.0.0 \
  --executor-memory 1g --total-executor-cores 4 \
  /work/jobs/pages_fr.py \
  --input '/work/data/pageviews/20261101/*.gz' \
  --output /work/results/20261101.json
```

Les résultats sont affichés dans le terminal et enregistrés en JSON. Le job analyse tous les fichiers correspondant au motif ; il ne vérifie pas que les 24 heures sont présentes. Vérifier la réussite du téléchargement avant d'interpréter les résultats comme ceux d'une journée complète.

## Vérifications et arrêt

```bash
python3 -m unittest discover -s tests -v
docker compose config --quiet
docker compose down
```

Les tests unitaires vérifient les filtres et les dates. `tests/check_report.py` vérifie les quatre résultats après une exécution réelle de Spark sur l'exemple. Aucun résultat de journée complète n'est fourni à ce stade.

L'interface du maître est sur http://localhost:18080. Celle du job est sur http://localhost:14040 pendant son exécution. Le suivi Prometheus/Grafana n'est pas inclus dans cette version.

## Structure

```text
compose.yaml           Cluster Spark : un maître et deux workers
telecharger.py         Téléchargement et validation des archives
jobs/pages_fr.py       Analyse distribuée et export JSON
examples/pageviews.txt Petit jeu de données synthétique
tests/                 Tests et vérification du rapport Spark
data/                  Archives téléchargées, ignorées par Git
results/               Rapports générés, ignorés par Git
```

## Publication sur GitHub

Après validation du TP, créer un dépôt GitHub vide nommé `wikimedia-spark`, puis :

```bash
git init -b main
git add .
git commit -m "Ajoute le TP d'analyse Wikimedia avec Spark"
git remote add origin https://github.com/VOTRE_IDENTIFIANT/wikimedia-spark.git
git push -u origin main
```

Remplacer `VOTRE_IDENTIFIANT` par votre compte. Les archives et résultats sont volontairement exclus du versionnement. Pour le rendu, ajouter une interprétation personnelle des résultats réels, la date analysée et les éventuelles captures demandées par l'enseignant.

## Références

- [Documentation des données Wikimedia](https://dumps.wikimedia.org/other/pageviews/readme.html)
- [Soumettre une application Spark 3.5.1](https://spark.apache.org/docs/3.5.1/submitting-applications.html)
