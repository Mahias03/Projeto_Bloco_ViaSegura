from datetime import date
from enum import Enum
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, model_validator

import logging
from functools import lru_cache
from threading import Lock
from typing import Annotated

import json
import sqlite3
from contextlib import closing
from fastapi.responses import JSONResponse

class UnidadeFederativa(str, Enum):
    AC = "AC"
    AL = "AL"
    AP = "AP"
    AM = "AM"
    BA = "BA"
    CE = "CE"
    DF = "DF"
    ES = "ES"
    GO = "GO"
    MA = "MA"
    MT = "MT"
    MS = "MS"
    MG = "MG"
    PA = "PA"
    PB = "PB"
    PR = "PR"
    PE = "PE"
    PI = "PI"
    RJ = "RJ"
    RN = "RN"
    RS = "RS"
    RO = "RO"
    RR = "RR"
    SC = "SC"
    SP = "SP"
    SE = "SE"
    TO = "TO"


class ClassificacaoAcidente(str, Enum):
    com_vitimas_fatais = "Com Vítimas Fatais"
    com_vitimas_feridas = "Com Vítimas Feridas"
    sem_vitimas = "Sem Vítimas"


class FaseDia(str, Enum):
    amanhecer = "Amanhecer"
    anoitecer = "Anoitecer"
    plena_noite = "Plena Noite"
    pleno_dia = "Pleno dia"

class NovoAcidente(BaseModel):
    data_inversa: date
    uf: UnidadeFederativa
    municipio: str = Field(min_length=2, max_length=100)
    classificacao_acidente: ClassificacaoAcidente
    fase_dia: FaseDia
    mortos: int = Field(default=0, ge=0)
    feridos: int = Field(default=0, ge=0)

class RespostaInicio(BaseModel):
    projeto: str
    mensagem: str
    status: str


class AcidenteConsultado(BaseModel):
    id: int | float | str
    data_inversa: str
    dia_semana: str
    horario: str
    uf: str
    br: int | float | str
    km: int | float | str
    municipio: str
    causa_acidente: str
    tipo_acidente: str
    classificacao_acidente: str
    fase_dia: str
    condicao_metereologica: str
    tipo_pista: str
    tracado_via: str
    pessoas: int | float | str
    mortos: int | float | str
    feridos: int | float | str
    feridos_leves: int | float | str
    feridos_graves: int | float | str
    veiculos: int | float | str
    latitude: int | float | str
    longitude: int | float | str


class RespostaConsultaAcidentes(BaseModel):
    quantidade: int
    acidentes: list[AcidenteConsultado]


class NoticiaConsultada(BaseModel):
    titulo: str
    subtitulo: str
    data_publicacao: str
    link: str
    fonte: str


class RespostaConsultaNoticias(BaseModel):
    quantidade: int
    noticias: list[NoticiaConsultada]


class AcidenteRecebido(NovoAcidente):
    id: str


class RespostaEnvioAcidente(BaseModel):
    mensagem: str
    registro: AcidenteRecebido

app = FastAPI(
    title="API Via Segura",
    description="API para consulta e envio de dados relacionados à segurança viária.",
    version="1.0.0"
)

@app.exception_handler(sqlite3.OperationalError)
async def tratar_erro_sqlite(request, erro):
    logging.error("Falha no SQLite: %s", erro)
    codigo = erro.sqlite_errorcode & 0xFF
    if codigo in (
        sqlite3.SQLITE_BUSY,
        sqlite3.SQLITE_LOCKED,
        sqlite3.SQLITE_CANTOPEN,
        sqlite3.SQLITE_READONLY,
    ):
        return JSONResponse(
            status_code=503, content={"detail": "Banco de cadastros indisponível."}
        )
    return JSONResponse(
        status_code=500, content={"detail": "Erro interno no banco de cadastros."}
    )

pasta_projeto = Path(__file__).parent

caminho_dados = (
    pasta_projeto
    / "02_data_ingest_understanding"
    / "data"
    / "acidentes_prf_2021_2025.parquet"
)

caminho_noticias = (
    pasta_projeto
    / "02_data_ingest_understanding"
    / "data"
    / "noticias_seguranca_viaria.csv"
)

banco_api = caminho_dados.parent / "cadastros_api.sqlite3"

def abrir_banco():
    conexao = sqlite3.connect(banco_api)
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS acidentes (
            id INTEGER PRIMARY KEY,
            dados TEXT NOT NULL
        )
    """)
    return conexao

@app.get("/", response_model=RespostaInicio)
def inicio():
    return {
        "projeto": "Via Segura",
        "mensagem": "API funcionando corretamente.",
        "status": "online"
    }

@lru_cache(maxsize=1)
def carregar_prf():
    return pd.read_parquet(caminho_dados)

@app.get("/acidentes", response_model=RespostaConsultaAcidentes)
def consultar_acidentes(
    uf: UnidadeFederativa | None = None,
    classificacao: ClassificacaoAcidente | None = None,
    fase_dia: FaseDia | None = None,
    limite: int = Query(
        default=20,
        ge=1,
        le=100
    )
):
    """Consulta acidentes da PRF e cadastros locais com filtros opcionais."""

    try:
        dados = carregar_prf()
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="O arquivo de acidentes não foi encontrado.")

    # Coloca os registros enviados antes dos acidentes da amostra.
    with closing(abrir_banco()) as conexao:
        linhas = conexao.execute("SELECT id, dados FROM acidentes ORDER BY id DESC")
        registros = [{"id": f"API-{numero}", **json.loads(dados_json)}
                     for numero, dados_json in linhas]

    if registros:
        recebidos = pd.DataFrame(registros).reindex(columns=dados.columns)
        dados = pd.concat([recebidos, dados], ignore_index=True)

    # Aplica somente os filtros recebidos pela API.
    if uf:
        dados = dados[dados["uf"].astype(str) == uf.value]

    if classificacao:
        dados = dados[
            dados["classificacao_acidente"].astype(str)
            == classificacao.value
        ]

    if fase_dia:
        dados = dados[
            dados["fase_dia"].astype(str)
            == fase_dia.value
        ]

    dados = dados.head(limite).astype(object).fillna("")

    return {
        "quantidade": len(dados),
        "acidentes": dados.to_dict(orient="records")
    }

@app.get("/noticias", response_model=RespostaConsultaNoticias)
def consultar_noticias(
    busca: str | None = None,
    limite: int = Query(
        default=10,
        ge=1,
        le=50
    )
):
    """Consulta as notícias coletadas, permitindo pesquisar uma palavra."""

    try:
        noticias = pd.read_csv(caminho_noticias)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="O arquivo de notícias não foi encontrado.")

    # Procura o termo nos títulos e subtítulos.
    if busca:
        filtro_titulo = noticias["titulo"].str.contains(
            busca,
            case=False,
            na=False,
            regex=False
        )

        filtro_subtitulo = noticias["subtitulo"].str.contains(
            busca,
            case=False,
            na=False,
            regex=False
        )

        noticias = noticias[filtro_titulo | filtro_subtitulo]

    noticias = noticias.head(limite).fillna("")

    return {
        "quantidade": len(noticias),
        "noticias": noticias.to_dict(orient="records")
    }

@app.post("/acidentes", status_code=201, response_model=RespostaEnvioAcidente)
def adicionar_acidente(novo_acidente: NovoAcidente):
    """Cadastra um acidente no banco local da API."""
    with closing(abrir_banco()) as conexao, conexao:
        cursor = conexao.execute(
            "INSERT INTO acidentes (dados) VALUES (?)",
            (novo_acidente.model_dump_json(),),
        )
        registro = {"id": f"API-{cursor.lastrowid}", **novo_acidente.model_dump(mode="json")}

    return {"mensagem": "Acidente recebido com sucesso.", "registro": registro}

class DadosResumo(BaseModel):
    estado: list[str]
    classificacao: list[str]
    fase_dia: list[str]
    acidentes: int = Field(ge=0, strict=True)
    mortos: int = Field(ge=0, strict=True)
    feridos: int = Field(ge=0, strict=True)
    acidentes_por_estado: dict[str, Annotated[int, Field(ge=0, strict=True)]]
    acidentes_por_fase_dia: dict[str, Annotated[int, Field(ge=0, strict=True)]]
    ano: list[int] = Field(default_factory=list)
    municipio: list[str] = Field(default_factory=list)
    rodovia: list[str] = Field(default_factory=list)

    # Confere se cada distribuição soma o total de acidentes.
    @model_validator(mode="after")
    def validar_contagens(self):
        if sum(self.acidentes_por_estado.values()) != self.acidentes:
            raise ValueError("A soma por estado deve ser igual ao total de acidentes.")

        if sum(self.acidentes_por_fase_dia.values()) != self.acidentes:
            raise ValueError("A soma por fase do dia deve ser igual ao total de acidentes.")

        return self



class RespostaResumo(BaseModel):
    tipo_analise: str
    dados: DadosResumo
    resumo: str

trava_modelo = Lock()

@lru_cache(maxsize=1)
def obter_recursos_modelo():
    # Carrega o modelo somente quando ele for necessário.
    from modelo_llm import carregar_modelo, gerar_resumo

    tokenizador, modelo = carregar_modelo()

    return tokenizador, modelo, gerar_resumo

@app.post("/resumo", response_model=RespostaResumo)
def resumir_acidentes(dados: DadosResumo):
    """Gera um resumo dos indicadores e filtros recebidos."""

    if dados.acidentes == 0:
        if dados.mortos > 0 or dados.feridos > 0:
            raise HTTPException(
                status_code=422,
                detail="Não pode haver mortos ou feridos quando há zero acidentes."
            )

        resumo = "Nenhum acidente foi encontrado na base disponível com os filtros informados."

    else:
        # Evita carregamentos ou gerações simultâneas no mesmo processo.
        with trava_modelo:
            try:
                tokenizador, modelo, gerar_resumo = obter_recursos_modelo()
            except Exception:
                logging.exception("Falha ao carregar o modelo local.")
                raise HTTPException(
                    status_code=503,
                    detail="O modelo local não está disponível. Verifique o terminal da API."
                )

            try:
                dados_modelo = dados.model_dump(mode="json")
                resumo = gerar_resumo(tokenizador, modelo, dados_modelo)

                if not resumo:
                    raise ValueError("O modelo retornou uma resposta vazia.")

            except Exception:
                logging.exception("Falha ao gerar o resumo.")
                raise HTTPException(
                    status_code=500,
                    detail="Não foi possível gerar o resumo. Verifique o terminal da API."
                )

    return {
        "tipo_analise": "Resumo dos acidentes filtrados",
        "dados": dados,
        "resumo": resumo
    }

class DadosNoticia(BaseModel):
    texto: str = Field(min_length=100, max_length=8000)


class RespostaNoticia(BaseModel):
    tipo_analise: str
    resumo: str


@app.post("/resumo-noticia", response_model=RespostaNoticia)
def resumir_noticia(dados: DadosNoticia):
    """Gera um resumo do texto de uma notícia."""

    if len(dados.texto.strip()) < 100:
        raise HTTPException(status_code=422, detail="O texto da notícia é muito curto.")

    with trava_modelo:
        try:
            tokenizador, modelo, _ = obter_recursos_modelo()
        except Exception:
            logging.exception("Falha ao carregar o modelo local.")
            raise HTTPException(status_code=503, detail="O modelo local não está disponível.")

        try:
            from modelo_llm import gerar_resumo_noticia

            resumo = gerar_resumo_noticia(tokenizador, modelo, dados.texto)

            if not resumo:
                raise ValueError("O modelo retornou uma resposta vazia.")

        except Exception:
            logging.exception("Falha ao gerar o resumo da notícia.")
            raise HTTPException(status_code=500, detail="Não foi possível gerar o resumo da notícia.")

    return {
        "tipo_analise": "Resumo de notícia",
        "resumo": resumo
    }