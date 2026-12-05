from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from pathlib import Path
import pandas as pd

url = "https://odsbrasil.gov.br/objetivo3/indicador361"
ler_grafico = """
    const serie = document.querySelector('#g1 svg')?.__data__?.[0]?.values;
    return serie?.map(ponto => [ponto.label, ponto.value]);
"""

with webdriver.Edge() as navegador:
    navegador.get(url)
    pontos = WebDriverWait(navegador, 30).until(
        lambda pagina: pagina.execute_script(ler_grafico)
    )

serie = {int(ano): float(taxa) for ano, taxa in pontos}
if len(pontos) != len(serie) or set(serie) != set(range(2000, 2025)):
    raise ValueError(f"Confira os anos extraídos: {sorted(serie)}")

print(f"{len(serie)} anos | 2024 = {serie[2024]:.2f}")

destino = Path(__file__).resolve().parent / "data" / "ods_3_6_1_brasil.csv"
dados = pd.DataFrame(sorted(serie.items()), columns=["ano", "obitos_por_100_mil"])
dados.to_csv(destino, index=False)