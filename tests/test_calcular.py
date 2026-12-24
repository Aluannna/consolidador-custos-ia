import pytest

from banco import conectar
from calcular import buscar_fora_do_padrao, calcular_totais, definir_periodos


def test_compara_os_mesmos_dias_do_mes_anterior(conexao):
    totais = calcular_totais(conexao, definir_periodos(conexao))
    energia = totais.iloc[0]

    assert energia["atual"] == 1200.0
    assert energia["anterior"] == 100.0  # o gasto de 30/11 fica de fora
    assert energia["variacao_pct"] == 1100.0


def test_acha_so_o_gasto_fora_do_padrao(conexao):
    fora = buscar_fora_do_padrao(conexao, definir_periodos(conexao))
    assert list(fora["id_lancamento"]) == ["LAN-5"]


def test_base_vazia_da_erro_claro():
    with pytest.raises(ValueError, match="vazia"):
        definir_periodos(conectar(":memory:"))