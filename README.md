# Via Segura

Avaliação de Trimestre (AT) de Projeto de Bloco — Inteligência Artificial Aplicada, desenvolvida por Matheus Afonso.

O Via Segura reúne 342.670 acidentes registrados pela PRF em rodovias federais de 2021 a 2025. O painel ajuda gestores de trânsito a escolher quais trechos e períodos investigar. A aplicação também apresenta o indicador nacional ODS 3.6.1 e gera resumos de acidentes e notícias com o Qwen local.

![Página inicial do Via Segura com um exemplo de decisão para o gestor](evidencias/inicio.png)

## Qual fase do dia investigar na BR-101/RJ?

Em 2025, o pleno dia concentrou 1.400 dos 2.415 acidentes registrados nesse recorte. A plena noite concentrou 83 das 138 mortes (60,1%). Se a prioridade é prevenir mortes, o gestor pode começar identificando os trechos com mais ocorrências fatais à noite.

Para reproduzir a análise, abra **Acidentes**, selecione **2025 → RJ → BR-101** e deixe os demais filtros vazios.

![Acidentes, mortos e feridos por fase do dia na BR-101/RJ em 2025](evidencias/acidentes_br101_rj_2025.png)

## Funcionalidades por página

| Página | O que o usuário pode fazer |
|---|---|
| Início | Conhecer o caso da BR-101/RJ e explorar a série nacional de mortalidade no trânsito do ODS 3.6.1, de 2000 a 2024. |
| Acidentes | Filtrar por ano, estado, município, rodovia, classificação e fase do dia. Comparar acidentes e vítimas, investigar tipos e causas, consultar o código IBGE e explorar o mapa. |
| Notícias | Pesquisar matérias do ONSV, explorar a nuvem de palavras e comparar o resumo do Qwen com a notícia original. |
| API | Consultar acidentes e notícias e cadastrar ocorrências em um banco SQLite local. |

Em **Acidentes**, o usuário também pode importar um CSV para a sessão, baixar os registros filtrados e solicitar um resumo experimental ao Qwen local.

## API Via Segura

A API foi desenvolvida com FastAPI e possui os seguintes endpoints:

| Método | Endpoint | Função |
|---|---|---|
| GET | `/` | Verificar o funcionamento da API |
| GET | `/acidentes` | Consultar acidentes e aplicar filtros |
| POST | `/acidentes` | Cadastrar um acidente no SQLite local |
| GET | `/noticias` | Consultar as notícias coletadas |
| POST | `/resumo` | Gerar um resumo dos indicadores e filtros recebidos |
| POST | `/resumo-noticia` | Gerar um resumo do texto de uma notícia |

A documentação interativa da API fica disponível em:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

Os cadastros enviados por `POST /acidentes` recebem um identificador próprio e continuam disponíveis em `GET /acidente`s após reiniciar a API. O banco SQLite é separado da base oficial da PRF.

Esses registros não alteram o arquivo original da PRF, não aparecem automaticamente na página comum de acidentes e são removidos quando o servidor da API é reiniciado.

## Coleta de conteúdo da web

**Notícias do ONSV.** O portal entrega as matérias em HTML. Os scripts usam Requests e BeautifulSoup para extrair os títulos, os links e os textos. A coleta seleciona até dez notícias, identifica o projeto acadêmico no cabeçalho das requisições e faz uma pausa de 0,5 segundo entre matérias. A página Notícias oferece o link original para conferir o resumo do Qwen. [Coleta das notícias](02_data_ingest_understanding/coletar_noticias.py) · [Extração dos textos](02_data_ingest_understanding/coletar_textos_noticias.py)

**Indicador ODS 3.6.1 do IBGE.** O portal monta o gráfico com JavaScript. O Selenium abre o Edge e aguarda a série ficar disponível. Antes de salvar o CSV, o script verifica se há exatamente um valor por ano de 2000 a 2024. A página Início lê o arquivo versionado. Em 2024, o portal, o CSV e o painel apresentaram 17,5 óbitos por lesões de trânsito por 100 mil habitantes no Brasil. [Coletor do indicador](02_data_ingest_understanding/coletar_ods.py)

## CRISP-DM no Via Segura

| Fase | Aplicação no projeto | Evidência |
|---|---|---|
| Entendimento do negócio | Definir como um gestor escolhe a rodovia e a fase do dia que merecem investigação. | [Project Charter](01_business_understanding/project_charter.md) |
| Entendimento dos dados | Identificar o que cada ocorrência da PRF representa, a cobertura das fontes e os limites da comparação. | [Data Summary Report](02_data_ingest_understanding/data_summary_report.md) |
| Preparação dos dados | Consolidar os cinco arquivos anuais da PRF, verificar os IDs e gerar o Parquet usado pelo painel e pela API. | [Preparação da base](02_data_ingest_understanding/preparar_base_prf.py) |
| Modelagem | Comparar duas versões do Qwen em CPU e ajustar os prompts para resumir indicadores e notícias. | [Escolha do modelo e testes](03_modeling/README.md) |
| Avaliação | Conferir os totais por fase do dia e comparar as afirmações do Qwen com a tabela da PRF e a matéria original. | [Testes de aceitação](05_acceptance/README.md) |
| Implantação | Reproduzir a instalação a partir do GitHub e executar Streamlit, FastAPI e Qwen localmente. | [Guia de implantação](04_deployment/README.md) |

## Estrutura do projeto

- `01_business_understanding`: Project Charter e entendimento do problema.
- `02_data_ingest_understanding`: dados, coleta de notícias e Data Summary Report.
- `03_modeling`: documentação da etapa de modelagem.
- `04_deployment`: documentação da implantação.
- `05_acceptance`: documentação dos testes e da aceitação.
- `pages`: páginas da aplicação Streamlit.
- `app.py`: configuração da navegação entre as páginas.
- `comum.py`: caminhos e funções compartilhadas.
- `api.py`: API desenvolvida com FastAPI.
- `requirements.txt`: dependências da aplicação Streamlit.
- `requirements_api.txt`: dependências necessárias para a API.
- `.gitignore`: arquivos e pastas que não devem ser enviados ao GitHub.
- `modelo_llm.py`: carregamento e execução local do modelo de linguagem.

## Como executar

Abra o terminal na pasta principal do projeto.

### 1. Criar o ambiente virtual

```powershell
py -m venv .venv
```

### 2. Ativar o ambiente no Windows

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Instalar as dependências

```powershell
python -m pip install -r requirements.txt
python -m pip check
```

### 4. Preparar o modelo local

Na primeira utilização em uma máquina, baixe o modelo:

```powershell
python -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen2.5-1.5B-Instruct')"
```

O download requer internet. Depois de baixado, o modelo é carregado do cache local e executado na CPU.

### 5. Executar a API

No primeiro terminal:

```powershell
python -m uvicorn api:app --reload
```

A API ficará disponível em:

[http://127.0.0.1:8000](http://127.0.0.1:8000)

### 6. Executar a aplicação

Mantenha a API funcionando e abra um segundo terminal. Ative novamente o ambiente virtual e execute:

```powershell
python -m streamlit run app.py
```

A aplicação será aberta no navegador. Para utilizar a página de integração com a API, os dois serviços precisam estar funcionando simultaneamente.

### 7. Atualizar as notícias

Antes da coleta, faça uma cópia de segurança do arquivo
`02_data_ingest_understanding/data/noticias_seguranca_viaria.csv`.

Depois, execute os dois scripts, nesta ordem:

```powershell
python 02_data_ingest_understanding\coletar_noticias.py
python 02_data_ingest_understanding\coletar_textos_noticias.py
```

O primeiro atualiza a lista de notícias. O segundo coleta os textos e preserva um backup do arquivo anterior de textos.

Se a coleta dos textos falhar, restaure a cópia da lista anterior para manter os dois arquivos correspondentes. Após a atualização, reinicieo Streamlit para carregar os arquivos atualizados.

## Fontes de dados

- [Dados Abertos da Polícia Rodoviária Federal](https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dados-abertos-da-prf)
- [Dicionário de Dados de Acidentes da PRF](https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dicionario-acidentes)
- [Observatório Nacional de Segurança Viária](https://www.onsv.org.br/comunicacao)
- [API de Localidades do IBGE](https://servicodados.ibge.gov.br/api/docs/localidades)

## Tecnologias utilizadas

- Python
- Pandas
- Streamlit
- FastAPI
- Uvicorn
- Pydantic
- Requests
- BeautifulSoup
- WordCloud
- Git e GitHub
- CSV e JSON
- PyTorch
- Transformers
- Hugging Face Hub

## Limitações atuais

O painel e a API consultam a base de 342.670 ocorrências registradas pela PRF em rodovias federais de 2021 a 2025. A rota GET /acidentes também inclui cadastros locais do SQLite, identificados pelo prefixo API-. Cada consulta retorna até 20 registros por padrão e aceita um limite de até 100.

A API é executada localmente. Os cadastros enviados por `POST /acidentes` ficam no SQLite e persistem após reiniciar o serviço. Os arquivos enviados por upload na página Acidentes ficam disponíveis durante a sessão do usuário.

A LLM é experimental e pode gerar textos incorretos, contraditórios ou incompletos. Os indicadores e a tabela devem ser usados para conferir seus resultados.

Os resumos das notícias devem ser conferidos com as matérias originais. Nos testes realizados, a geração levou aproximadamente entre 3 a 4 minutos, podendo variar conforme a notícia e o computador.

## Melhorias futuras

- Avaliar os resumos do Qwen em mais notícias e recortes da PRF, verificando a fidelidade dos números, períodos e categorias.
- Hospedar o painel e a API em um ambiente com recursos para executar o Qwen e armazenamento persistente para o SQLite.