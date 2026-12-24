from datetime import datetime
import pytest
from limpeza import converter_data, converter_valor, ler_csv, limpar_descricao


def test_data_brasileira_le_dia_antes_do_mes():
    assert converter_data("12/10/2026") == datetime(2026, 10, 12)


def test_valor_nos_dois_formatos_da_o_mesmo_numero():
    assert converter_valor("1.234,56") == 1234.56
    assert converter_valor("1234.56") == 1234.56


def test_descricao_perde_acento_maiuscula_e_espacos():
    assert limpar_descricao("  PEDÁGIO  Caminhão ") == "pedagio caminhao"


def test_csv_sem_coluna_obrigatoria_da_erro(tmp_path):
    arquivo = tmp_path / "ruim.csv"
    arquivo.write_text("id_lancamento;valor\nLAN-1;10,00\n", encoding="utf-8")

    with pytest.raises(ValueError):
        ler_csv(arquivo)