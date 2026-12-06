# Implantação do Via Segura

A versão do AT foi validada localmente no Windows com Python 3.14 e execução do Qwen em CPU. Para instalar as dependências, baixar o modelo e iniciar os dois serviços, siga o [guia de execução](../README.md#como-executar).

O repositório inclui a base da PRF em Parquet e os CSVs de notícias e do indicador ODS 3.6.1. O professor pode explorar esses dados sem repetir as coletas. O primeiro download do Qwen exige internet. As gerações seguintes usam o modelo em cache.

## Como verificar a instalação

1. Abra a [documentação da API](http://127.0.0.1:8000/docs) e confira as seis rotas.
2. No Streamlit, abra a página API, selecione RJ, defina o limite em 100 e consulte os acidentes. Confira se a tabela retorna 100 registros do RJ.
3. Em Acidentes, selecione 2025, RJ e BR-101. Confira os cartões e solicite o resumo experimental. Os valores de referência estão no [guia de aceitação](../05_acceptance/README.md).

## Hospedagem

A entrega utiliza execução local. Para hospedar o painel e a API em servidores separados, será necessário configurar o endereço da API no Streamlit, reservar recursos para o Qwen e disponibilizar armazenamento persistente para o SQLite.