# Aceitação do Via Segura

## Verificações da entrega final (AT)

| Teste | Resultado observado |
|---|---|
| Instalação | Em uma cópia do GitHub, `pip check` confirmou a compatibilidade das dependências. O Qwen foi baixado e carregado em um cache novo. |
| Base PRF | Sem filtros, o painel exibiu 342.670 acidentes, 28.671 mortos e 391.546 feridos. Os totais anuais de 2021 a 2025 foram conferidos. |
| Decisão do gestor | Na BR-101/RJ em 2025, houve 2.415 acidentes, 138 mortos e 2.987 feridos. A plena noite concentrou 83 mortes (60,1%). [Ver tabela por fase](../evidencias/acidentes_br101_rj_2025.png) |
| Arquivos e sessão | O CSV exportado preservou os totais do recorte. Uma ocorrência fictícia elevou a contagem a 2.416, permaneceu após trocar e limpar o filtro e foi removida, restaurando 2.415. |
| Fontes externas | A consulta municipal retornou o código 3304557 para o Rio de Janeiro. No ODS 3.6.1, portal, CSV e painel coincidiram em 17,5 óbitos por 100 mil habitantes em 2024. |
| API e persistência | O formulário ofereceu 27 UFs. O cadastro `API-1` permaneceu disponível após reiniciar o serviço. Em teste isolado, o banco inacessível gerou HTTP 503 na consulta e no cadastro. |
| Resumos do Qwen | O resumo de acidentes reproduziu os filtros e os três totais. Na notícia dos Detrans, o prompt revisado acertou a abrangência nacional e omitiu quantos órgãos melhoraram. [Comparação dos prompts](../03_modeling/README.md) |

## Testes do TP5 realizados

- Duas notícias foram resumidas pela aplicação, com retorno HTTP 200.
- Um texto com menos de 100 caracteres foi rejeitado com HTTP 422.
- Um dos resumos apresentou erro na interpretação de um número; por isso, a conferência com a notícia original continua necessária.
- Com a API desligada, a aplicação apresentou uma mensagem de erro de conexão.