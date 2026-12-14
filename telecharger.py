"""Télécharge les fichiers horaires Wikimedia, sans dépendance Python externe."""

import argparse
from datetime import datetime
import gzip
from pathlib import Path
import shutil
from urllib.request import Request, urlopen


def valid_date(value):
    try:
        date = datetime.strptime(value, "%Y%m%d")
        if date.strftime("%Y%m%d") != value:
            raise ValueError()
    except ValueError:
        raise argparse.ArgumentTypeError("Date attendue : AAAAMMJJ, par exemple 20261101")
    return value


def verify_gzip(path):
    with gzip.open(path, "rb") as stream:
        while stream.read(1024 * 1024):
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dates", nargs="+", type=valid_date)
    parser.add_argument("--hours", nargs="+", type=int, choices=range(24), default=list(range(24)))
    parser.add_argument("--destination", type=Path, default=Path(__file__).parent / "data/pageviews")
    args = parser.parse_args()
    failures = 0
    for day in args.dates:
        folder = args.destination / day
        folder.mkdir(parents=True, exist_ok=True)
        for hour in sorted(set(args.hours)):
            name = f"pageviews-{day}-{hour:02d}0000.gz"
            target = folder / name
            temporary = target.with_suffix(".part")
            try:
                if target.exists():
                    try:
                        verify_gzip(target)
                        print(f"Déjà présent et valide : {name}")
                        continue
                    except (OSError, EOFError):
                        print(f"Archive invalide, nouveau téléchargement : {name}")
                url = f"https://dumps.wikimedia.org/other/pageviews/{day[:4]}/{day[:4]}-{day[4:6]}/{name}"
                request = Request(url, headers={"User-Agent": "TP-Wikipedia-Spark/1.0 (educational project)"})
                with urlopen(request, timeout=120) as response, temporary.open("wb") as output:
                    shutil.copyfileobj(response, output)
                verify_gzip(temporary)
                temporary.replace(target)
                print(f"Téléchargé : {name}")
            except (OSError, EOFError) as error:
                temporary.unlink(missing_ok=True)
                failures += 1
                print(f"Échec pour {name} : {error}")
    if failures:
        raise SystemExit(f"{failures} échec(s). Relancer la commande pour réessayer.")


if __name__ == "__main__":
    main()
