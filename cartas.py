"""Lê as cartas do cards.csv: (número, nome, cima, direita, baixo, esquerda)."""
import csv
import re
from pathlib import Path

PASTA = Path(__file__).parent / "assets" / "cards"


def carregar():
    cartas = []
    with open(PASTA / "cards.csv", encoding="utf-16", newline="") as arquivo:
        for linha in csv.DictReader(arquivo, delimiter=";"):
            v = {lado: int(n) for lado, n in re.findall(r"(\w+):(\d+)", linha["ranks"])}
            cartas.append((int(linha["id"]), linha["name"], v["UP"], v["RIGHT"], v["DOWN"], v["LEFT"]))
    return cartas


CARTAS = carregar()
