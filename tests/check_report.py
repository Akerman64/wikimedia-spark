"""Vérifie le résultat réel de Spark sur le jeu synthétique fourni."""
import json
from pathlib import Path

report = json.loads(Path("results/demo.json").read_text())
assert report["pages_distinctes"] == 3, report
assert report["vues_totales"] == 31, report
assert report["top_10"] == [["Paris", 17], ["Tour_Eiffel", 10], ["Victor_Hugo", 4]], report
assert report["vues_par_nombre_de_mots"] == [[1, 17], [2, 14]], report
print("Résultats Spark conformes : 3 pages et 31 vues.")
