import unicodedata
from datetime import datetime
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
PASTA_ENTRADA = RAIZ / "dados" / "entrada"
COLUNAS = ["id_lancamento", "data", "descricao", "centro_custo", "valor"]


def ler_csv(caminho):
    """Lê um CSV separado por ; ou , e mantém tudo como texto."""
    tabela = pd.read_csv(caminho, sep=None, engine="python", dtype=str)

    faltando = [coluna for coluna in COLUNAS if coluna not in tabela.columns]
    if faltando:
        raise ValueError(f"{caminho.name}: faltam as colunas {faltando}")

    tabela["arquivo"] = caminho.name
    return tabela

def converter_data(texto):
    """Converte 05/01/2026 ou 2026-01-05 em data."""
    texto = texto.strip()
    formato = "%d/%m/%Y" if "/" in texto else "%Y-%m-%d"
    return datetime.strptime(texto, formato)


def converter_valor(texto):
    """Converte 1.234,56 ou 1234.56 em número."""
    texto = texto.strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    return float(texto)


def limpar_descricao(texto):
    """Deixa em minúsculas, sem acentos e sem espaços sobrando."""
    letras = unicodedata.normalize("NFKD", texto.lower())
    sem_acento = "".join(letra for letra in letras if not unicodedata.combining(letra))
    return " ".join(sem_acento.split())


def limpar(tabela):
    """Aplica as regras de limpeza na tabela inteira."""
    limpa = tabela.copy()
    limpa["id_lancamento"] = limpa["id_lancamento"].str.strip()
    limpa["data"] = limpa["data"].map(converter_data)
    limpa["valor"] = limpa["valor"].map(converter_valor)
    limpa["descricao_limpa"] = limpa["descricao"].map(limpar_descricao)
    return limpa


if __name__ == "__main__":
    arquivos = sorted(PASTA_ENTRADA.glob("*.csv"))
    tabelas = [limpar(ler_csv(arquivo)) for arquivo in arquivos]
    lote = pd.concat(tabelas, ignore_index=True)

    print(lote[["data", "valor", "descricao_limpa"]].head())
    print(lote[["data", "valor"]].dtypes)
    print("Descrições antes:", lote["descricao"].nunique())
    print("Descrições depois:", lote["descricao_limpa"].nunique())