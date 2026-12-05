from pathlib import Path
from zipfile import ZipFile

import pandas as pd

from conferir_bases_prf import escolher_zip, localizar_csv


def ler_ano(pasta, ano):
    caminho = escolher_zip(pasta, ano)

    with ZipFile(caminho) as pacote:
        with pacote.open(localizar_csv(pacote, ano)) as arquivo:
            dados = pd.read_csv(arquivo, sep=";", encoding="latin-1", dtype="string")

    datas = pd.to_datetime(dados["data_inversa"], format="%Y-%m-%d")
    if dados.empty or datas.isna().any() or not datas.dt.year.eq(ano).all():
        raise ValueError(f"Confira as datas do arquivo de {ano}.")

    dados["ano"] = datas.dt.year
    dados["mes"] = datas.dt.month

    for coluna in ["pessoas", "mortos", "feridos", "feridos_leves",
                   "feridos_graves", "ilesos", "ignorados", "veiculos"]:
        dados[coluna] = pd.to_numeric(dados[coluna]).astype("Int64")

    for coluna in ["km", "latitude", "longitude"]:
        dados[coluna] = pd.to_numeric(dados[coluna].str.replace(",", ".", regex=False))

    return dados


def main():
    pasta = Path.home() / "Downloads"
    tabelas = [ler_ano(pasta, ano) for ano in range(2021, 2026)]

    if any(set(t.columns) != set(tabelas[0].columns) for t in tabelas[1:]):
        raise ValueError("As colunas dos arquivos anuais são diferentes.")

    base = pd.concat(tabelas, ignore_index=True)
    ids = base["id"].str.strip()
    if ids.fillna("").eq("").any() or ids.duplicated().any():
        raise ValueError("A base contém IDs vazios ou duplicados.")

    destino = Path(__file__).parent / "data" / "acidentes_prf_2021_2025.parquet"
    destino.parent.mkdir(exist_ok=True)
    base.to_parquet(destino, engine="pyarrow", index=False)

    print(base.groupby("ano").agg(
        ocorrencias=("id", "size"),
        mortos=("mortos", "sum"),
        feridos=("feridos", "sum"),
    ))
    print(f"Total: {len(base):,} ocorrências".replace(",", "."))
    print(f"Base salva em: {destino}")


if __name__ == "__main__":
    main()