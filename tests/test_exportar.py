import pandas as pd

from exportar import exportar


def test_painel_recebe_os_mesmos_numeros_da_base(conexao, tmp_path):
    exportar(conexao, "Resumo de teste", pasta=tmp_path)

    gastos = pd.read_parquet(tmp_path / "gastos.parquet")
    por_periodo = gastos.groupby("periodo")["valor"].sum()

    assert len(gastos) == 5
    assert por_periodo["Atual"] == 1200.0
    assert por_periodo["Anterior"] == 100.0
    assert list(gastos.loc[gastos["fora_do_padrao"], "id_lancamento"]) == ["LAN-5"]