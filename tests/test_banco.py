from datetime import datetime

import pandas as pd

from banco import conectar, salvar_gastos


def criar_lote(valor):
    return pd.DataFrame([{
        "id_lancamento": "LAN-000001",
        "data": datetime(2026, 10, 12),
        "descricao": "Conta de luz",
        "descricao_limpa": "conta de luz",
        "centro_custo": "Produção",
        "valor": valor,
        "arquivo": "teste.csv",
    }])


def test_mesmo_id_fica_com_o_valor_mais_recente():
    conexao = conectar(":memory:")

    salvar_gastos(conexao, criar_lote(100.0))
    resultado = salvar_gastos(conexao, criar_lote(150.0))

    linhas = conexao.execute("SELECT valor FROM gastos").fetchall()
    assert linhas == [(150.0,)]
    assert resultado["valor_alterado"] == ["LAN-000001"]
    conexao.close()