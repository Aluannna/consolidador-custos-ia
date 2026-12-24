import pandas as pd
import pytest

from banco import conectar, salvar_categorias, salvar_gastos


@pytest.fixture
def conexao():
    """Banco temporário com 5 gastos de Energia."""
    gastos = [
        ("LAN-1", "2026-11-10", 100.0),
        ("LAN-2", "2026-11-30", 100.0),
        ("LAN-3", "2026-12-05", 100.0),
        ("LAN-4", "2026-12-10", 100.0),
        ("LAN-5", "2026-12-24", 1000.0),
    ]
    lote = pd.DataFrame(gastos, columns=["id_lancamento", "data", "valor"])
    lote["data"] = pd.to_datetime(lote["data"])
    lote = lote.assign(
        descricao="Conta de luz",
        descricao_limpa="conta de luz",
        centro_custo="Produção",
        arquivo="teste.csv",
    )
    banco = conectar(":memory:")
    salvar_gastos(banco, lote)
    salvar_categorias(banco, {"conta de luz": "Energia"})
    yield banco
    banco.close()