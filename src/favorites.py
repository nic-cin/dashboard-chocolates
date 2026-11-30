"""Favoritos do usuário: CRUD gravado em arquivo CSV.

Os favoritos ficam em um dicionário {chave: registro}, onde a chave identifica o
chocolate ("Fabricante | Barra | Origem") e o registro é outro dicionário.
"""

import csv
from pathlib import Path

FAVORITES_PATH = Path(__file__).parent.parent / "favoritos.csv"
FIELDS = ["key", "bar", "maker", "origin", "rating", "my_rating", "comment"]


def make_key(chocolate):
    """Chave única do chocolate, usada como chave do dicionário de favoritos."""
    return f"{chocolate['maker']} | {chocolate['bar']} | {chocolate['origin']}"


def read_favorites():
    """Lê o arquivo e devolve {chave: registro}. Se o arquivo ainda não existe, devolve {}."""
    favorites = {}
    try:
        with open(FAVORITES_PATH, "r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                row["rating"] = float(row["rating"])
                row["my_rating"] = float(row["my_rating"])
                favorites[row["key"]] = row
    except FileNotFoundError:
        pass
    return favorites


def save_favorites(favorites):
    """Regrava o arquivo inteiro. O modo "w" cria o arquivo se ele não existir."""
    with open(FAVORITES_PATH, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        for favorite in favorites.values():
            writer.writerow(favorite)


def add_favorite(favorites, chocolate, my_rating, comment):
    """Adiciona um favorito. Devolve um dicionário novo e deixa o original intacto."""
    key = make_key(chocolate)
    new_favorites = favorites.copy()
    new_favorites[key] = {
        "key": key,
        "bar": chocolate["bar"],
        "maker": chocolate["maker"],
        "origin": chocolate["origin"],
        "rating": chocolate["rating"],
        "my_rating": my_rating,
        "comment": comment,
    }
    save_favorites(new_favorites)
    return new_favorites


def update_favorite(favorites, key, my_rating, comment):
    """Altera a nota e o comentário de um favorito. Devolve um dicionário novo."""
    new_favorites = favorites.copy()
    record = new_favorites[key].copy()
    record.update({"my_rating": my_rating, "comment": comment})
    new_favorites[key] = record
    save_favorites(new_favorites)
    return new_favorites


def remove_favorite(favorites, key):
    """Remove um favorito. Devolve um dicionário novo."""
    new_favorites = favorites.copy()
    del new_favorites[key]
    save_favorites(new_favorites)
    return new_favorites