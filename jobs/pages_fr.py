"""Analyse quotidienne des consultations françaises avec l'API RDD."""

import argparse
import json
from pathlib import Path


def parse_page(line):
    """Retourne (titre, vues), ou None si la ligne doit être ignorée."""
    fields = line.split()
    if len(fields) != 4:
        return None
    project, title, views, _ = fields
    if project not in {"fr", "fr.m"} or title == "-" or ":" in title:
        return None
    try:
        views = int(views)
    except ValueError:
        return None
    return (title, views) if views >= 0 else None


def analyze(lines):
    """Agrège les heures et les plateformes avant de répondre aux questions."""
    totals = (lines.map(parse_page).filter(lambda row: row is not None)
              .reduceByKey(lambda a, b: a + b).cache())
    try:
        return {
            "pages_distinctes": totals.count(),
            "vues_totales": int(totals.values().sum()),
            "top_10": totals.takeOrdered(10, key=lambda row: (-row[1], row[0])),
            "vues_par_nombre_de_mots": sorted(
                totals.map(lambda row: (len(row[0].split("_")), row[1]))
                .reduceByKey(lambda a, b: a + b).collect()
            ),
        }
    finally:
        totals.unpersist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Fichier ou motif de fichiers .gz")
    parser.add_argument("--output", help="Chemin du rapport JSON sur le driver")
    args = parser.parse_args()
    from pyspark.sql import SparkSession

    spark = SparkSession.builder.appName("TP-Wikipedia-FR").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    try:
        lines = spark.sparkContext.textFile(args.input)
        report = {"source": args.input, "partitions": lines.getNumPartitions(), **analyze(lines)}
        rendered = json.dumps(report, ensure_ascii=False, indent=2)
        print(rendered)
        if args.output:
            destination = Path(args.output)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(rendered + "\n", encoding="utf-8")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
