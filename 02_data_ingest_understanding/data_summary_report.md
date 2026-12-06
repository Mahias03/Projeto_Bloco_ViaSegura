# Data Summary Report — Via Segura

## 1. Objetivo do documento

Este documento apresenta as fontes, as principais características e os objetivos de uso dos dados utilizados no projeto Via Segura.

## 2. Dados de acidentes da PRF

A principal fonte do projeto é a base de dados abertos da Polícia Rodoviária Federal:

[Dados Abertos da Polícia Rodoviária Federal](https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dados-abertos-da-prf)

Os dados são disponibilizados em arquivos CSV e organizados por ocorrência. Cada linha representa um acidente registrado em uma rodovia federal.

A página Acidentes utiliza `02_data_ingest_understanding/data/acidentes_prf_2021_2025.parquet`, gerado por `preparar_base_prf.py` a partir dos cinco arquivos anuais da PRF. São 342.670 ocorrências, 28.671 mortos e 391.546 feridos. Os totais de cada ano foram conferidos no painel.

As principais informações utilizadas são:

| Grupo | Colunas | Objetivo |
|---|---|---|
| Identificação | id, data_inversa e horario | Identificar a ocorrência e o momento do acidente |
| Localização | uf, br, km e municipio | Identificar onde o acidente ocorreu |
| Características | causa_acidente, tipo_acidente, classificacao_acidente e fase_dia | Analisar as condições da ocorrência |
| Consequências | pessoas, mortos e feridos | Gerar os indicadores da aplicação |
| Coordenadas | latitude e longitude | Localizar os acidentes no mapa interativo |

Na aplicação, esses dados são utilizados nos filtros, indicadores e na tabela de acidentes.

## 3. Fontes complementares

### Notícias do Observatório Nacional de Segurança Viária

A segunda fonte utilizada é a página de comunicação do Observatório Nacional de Segurança Viária:

[Comunicação do Observatório Nacional de Segurança Viária](https://www.onsv.org.br/comunicacao)

As notícias são coletadas com Requests e BeautifulSoup. O script obtém o título, subtítulo, data de publicação, link e fonte das dez primeiras matérias encontradas.

O resultado é armazenado em:

`02_data_ingest_understanding/data/noticias_seguranca_viaria.csv`

Esses dados são utilizados na pesquisa de notícias, na tabela de conteúdos, no gráfico de frequência e na nuvem de palavras.

Para a sumarização, um segundo script acessa os links das notícias e extrai o texto das matérias. Os textos são armazenados em `02_data_ingest_understanding/data/noticias_com_texto.csv`.

Na aplicação, o usuário seleciona uma notícia e solicita um resumo. O texto coletado é enviado à API e processado localmente pelo modelo Qwen2.5-1.5B-Instruct.

O uso de Selenium foi avaliado, mas não foi necessário porque o conteúdo utilizado já está presente no HTML obtido pelo Requests. BeautifulSoup atende à necessidade atual com menor complexidade e tempo de execução. 

### Indicador nacional ODS 3.6.1

A página Início apresenta a taxa brasileira de mortalidade por lesões de trânsito entre 2000 e 2024. O coletor usa Selenium com Microsoft Edge para ler o gráfico após o carregamento por JavaScript. Em 2024, o portal, o CSV e o painel apresentaram 17,5 óbitos por 100 mil habitantes. [Fonte oficial](https://odsbrasil.gov.br/objetivo3/indicador361)

O painel lê o CSV versionado. Para refazer a coleta, execute`python 02_data_ingest_understanding/coletar_ods.py` na raiz do projeto,com o ambiente virtual ativo, Edge instalado e acesso à internet.

## 4. Upload e download de dados

A aplicação permite o envio de arquivos CSV com todas as colunas da base consolidada de acidentes.

As colunas do arquivo são verificadas antes da inclusão. Os novos registros são combinados com a base existente e as duplicidades são removidas.

Os dados enviados são mantidos durante a sessão do usuário, mas não são gravados permanentemente. Também é possível baixar os registros apresentados após a aplicação dos filtros.

No teste da BR-101/RJ em 2025, o CSV exportado continha 2.415 acidentes, 138 mortos e 2.987 feridos. O reenvio do mesmo arquivo preservou os três totais. A inclusão de uma ocorrência fictícia com ID próprio elevou a contagem para 2.416. Após aplicar e limpar o filtro de fase do dia, o painel voltou a exibir 2.416. A remoção dos dados enviados restaurou as 2.415 ocorrências originais.

## 5. Tratamentos realizados

Os principais tratamentos são:

- verificação das colunas dos arquivos enviados;
- remoção de registros duplicados;
- conversão das quantidades de mortos e feridos para valores numéricos, considerando valores ausentes ou não numéricos como zero;
- tratamento de valores ausentes;
- Aplicação de filtros por ano, estado, município, rodovia, classificação e fase do dia.
- Consulta do código municipal pela API de Localidades do IBGE quando há um único estado e um único município selecionados.
- Exibição de até 5.000 pontos com coordenadas válidas no mapa. Esse limite se aplica apenas ao mapa. Os indicadores consideram todos os registros filtrados.
- separação e contagem das palavras das notícias;
- remoção de palavras comuns na análise textual;
- utilização de cache para evitar processamentos repetidos.
- extração do texto das notícias a partir das páginas originais;
- validação do tamanho do texto enviado para sumarização.

## 6. Qualidade e limitações

A base reúne ocorrências registradas pela PRF em rodovias federais de 2021 a 2025. Cada ID identifica uma ocorrência e não há IDs repetidos. Os indicadores mostram contagens absolutas. Para comparar o risco entre rodovias, seria necessário conhecer também o volume de tráfego.

A coleta das notícias depende da estrutura da página do Observatório. Caso o site seja alterado, o script poderá precisar de ajustes.

Os arquivos enviados pelo usuário também precisam possuir as mesmas colunas da base utilizada pelo projeto.

Os resumos gerados pela IA podem conter erros e devem ser comparados com a notícia original. Em um dos testes, o modelo informou que 19 Detrans foram avaliados, quando esse número se referia aos que apresentaram melhora. O tempo de geração também pode variar conforme o texto e os recursos do computador.

## 7. API do projeto

O projeto possui uma API desenvolvida com FastAPI para disponibilizar os dados em formato JSON.

As principais rotas são:

- `GET /acidentes`: consulta acidentes com filtros opcionais;
- `POST /acidentes`: recebe e valida um novo registro;
- `GET /noticias`: consulta as notícias coletadas.
- `POST /resumo`: recebe filtros e indicadores e retorna um resumo textual.
- `POST /resumo-noticia`: recebe o texto de uma notícia e retorna um resumo gerado pela LLM.

A documentação interativa fica disponível em `/docs`.

A rota POST /acidentes salva os cadastros em um banco SQLite local, separado da base oficial da PRF. Após reiniciar a API, GET /acidentes?limite=1 retornou o mesmo cadastro de teste (API-1), confirmando a persistência.

## 8. Resumo dos acidentes com LLM

A página de acidentes calcula os totais de acidentes, mortos e feridos, além das contagens por estado e fase do dia. Os filtros e os indicadores são enviados em JSON para a rota `POST /resumo`.

A API valida a estrutura e as contagens recebidas. Para resultados com acidentes, o modelo Qwen2.5-1.5B-Instruct, executado localmente, gera um texto curto. Quando não há acidentes, a API retorna uma mensagem pronta sem chamar a LLM.

O texto gerado é experimental e pode conter erros ou contradições. Os indicadores e a tabela devem ser consultados para conferência.

## 9. Validação dos indicadores no painel

Com os filtros de 2025, RJ e BR-101, o painel apresentou 2.415 acidentes,
138 mortos e 2.987 feridos. A soma das quatro fases do dia coincidiu com
os três totais exibidos nos cartões.

O pleno dia concentrou o maior número de acidentes (1.400). A plena noite
concentrou 83 das 138 mortes (60,1%). Se a prioridade do gestor é prevenir
mortes, esse resultado justifica investigar primeiro os trechos com
ocorrências fatais em plena noite. A comparação de risco entre períodos
exigiria dados sobre o volume de tráfego.

[Ver filtros e tabela no painel](../evidencias/acidentes_br101_rj_2025.png)