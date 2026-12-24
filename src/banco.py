import sqlite3
from pathlib import Path


RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_BANCO = RAIZ / "dados" / "custos.db"

CRIAR_TABELA = """
CREATE TABLE IF NOT EXISTS gastos (
    id_lancamento   TEXT PRIMARY KEY,
    data            TEXT NOT NULL,
    descricao       TEXT NOT NULL,
    descricao_limpa TEXT NOT NULL,
    centro_custo    TEXT NOT NULL,
    valor           REAL NOT NULL,
    arquivo         TEXT NOT NULL
)
"""

SALVAR_GASTO = """
INSERT INTO gastos VALUES (?, ?, ?, ?, ?, ?, ?)
ON CONFLICT (id_lancamento) DO UPDATE SET
    data = excluded.data,
    descricao = excluded.descricao,
    descricao_limpa = excluded.descricao_limpa,
    centro_custo = excluded.centro_custo,
    valor = excluded.valor,
    arquivo = excluded.arquivo
"""


def conectar(caminho=ARQUIVO_BANCO):
    """Abre o banco e cria a tabela, se ainda não existir."""
    conexao = sqlite3.connect(caminho)
    conexao.execute(CRIAR_TABELA)
    return conexao


def salvar_gastos(conexao, lote):
    """Salva o lote. ID repetido atualiza a linha que já existe."""
    resultado = {"novos": 0, "repetidos": 0, "valor_alterado": []}

    with conexao:
        for gasto in lote.itertuples():
            antigo = conexao.execute(
                "SELECT valor FROM gastos WHERE id_lancamento = ?",
                (gasto.id_lancamento,),
            ).fetchone()

            if antigo is None:
                resultado["novos"] += 1
            else:
                resultado["repetidos"] += 1
                if antigo[0] != gasto.valor:
                    resultado["valor_alterado"].append(gasto.id_lancamento)

            conexao.execute(SALVAR_GASTO, (
                gasto.id_lancamento,
                gasto.data.strftime("%Y-%m-%d"),
                gasto.descricao,
                gasto.descricao_limpa,
                gasto.centro_custo,
                gasto.valor,
                gasto.arquivo,
            ))

    return resultado


