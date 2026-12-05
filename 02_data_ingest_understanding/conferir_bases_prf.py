"""Confere os arquivos anuais da PRF agrupados por ocorrência, sem alterar os dados."""

import argparse
import csv
import hashlib
import re
from io import TextIOWrapper
from pathlib import Path
from zipfile import BadZipFile, ZipFile


def localizar_csv(zip_aberto, ano):
    nome = f"datatran{ano}.csv"
    candidatos = [p for p in zip_aberto.namelist() if Path(p).name.lower() == nome]
    if len(candidatos) != 1:
        raise ValueError(f"{zip_aberto.filename}: esperado exatamente um {nome}.")
    return candidatos[0]


def escolher_zip(pasta, ano):
    padrao = re.compile(rf"datatran{ano}(?: \(\d+\))?\.zip", re.IGNORECASE)
    arquivos = sorted(p for p in pasta.iterdir() if p.is_file() and padrao.fullmatch(p.name))
    if not arquivos:
        raise ValueError(f"Falta o ZIP de {ano} em {pasta}.")
    if len(arquivos) > 1:
        assinaturas = set()
        for caminho in arquivos:
            with ZipFile(caminho) as pacote, pacote.open(localizar_csv(pacote, ano)) as csv_interno:
                assinaturas.add(hashlib.file_digest(csv_interno, "sha256").hexdigest())
        nomes = ", ".join(p.name for p in arquivos)
        if len(assinaturas) > 1:
            raise ValueError(f"{ano}: os CSVs diferem entre {nomes}. Confira qual versão veio da PRF antes de prosseguir.")
        print(f"{ano}: as cópias contêm o mesmo CSV. O ano será contado uma vez.")
    return next((p for p in arquivos if p.name.lower() == f"datatran{ano}.zip"), arquivos[0])


def contar_ocorrencias(caminho, ano, ids_vistos):
    with ZipFile(caminho) as pacote, pacote.open(localizar_csv(pacote, ano)) as arquivo:
        leitor = csv.DictReader(TextIOWrapper(arquivo, encoding="latin-1", newline=""), delimiter=";")
        if not {"id", "data_inversa"}.issubset(leitor.fieldnames or []):
            raise ValueError(f"{caminho.name}: faltam id ou data_inversa no cabeçalho.")
        quantidade = 0
        for registro in leitor:
            identificador = (registro["id"] or "").strip()
            if not identificador or identificador in ids_vistos:
                raise ValueError(f"{caminho.name}, linha {leitor.line_num}: ID vazio ou repetido ({identificador!r}).")
            if not (registro["data_inversa"] or "").startswith(f"{ano}-"):
                raise ValueError(f"{caminho.name}, linha {leitor.line_num}: confira a data da ocorrência.")
            ids_vistos.add(identificador)
            quantidade += 1
    if not quantidade:
        raise ValueError(f"{caminho.name}: CSV sem ocorrências.")
    return quantidade


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", nargs="?", type=Path, default=Path.home() / "Downloads")
    pasta = parser.parse_args().pasta
    ids_vistos = set()
    for ano in range(2021, 2026):
        caminho = escolher_zip(pasta, ano)
        quantidade = contar_ocorrencias(caminho, ano, ids_vistos)
        print(f"{ano}: {quantidade:,} ocorrências".replace(",", "."))
    print(f"Total: {len(ids_vistos):,} ocorrências".replace(",", "."))


if __name__ == "__main__":
    try:
        main()
    except (OSError, BadZipFile, ValueError, csv.Error) as erro:
        raise SystemExit(f"Conferência interrompida: {erro}")
