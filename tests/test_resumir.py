import resumir


def test_valor_em_reais():
    assert resumir.em_reais(1234.5) == "R$ 1.234,50"


def test_resumo_com_numero_certo_e_aceito(conexao, monkeypatch, tmp_path):
    monkeypatch.setattr(resumir, "ARQUIVO_RESUMO", tmp_path / "resumo.txt")
    monkeypatch.setattr(resumir, "pedir_resumo", lambda fatos: "Total de R$ 1.200,00.")

    assert resumir.gerar_resumo(conexao) == "Total de R$ 1.200,00."


def test_resumo_com_numero_inventado_e_recusado(conexao, monkeypatch, tmp_path):
    monkeypatch.setattr(resumir, "ARQUIVO_RESUMO", tmp_path / "resumo.txt")
    monkeypatch.setattr(resumir, "pedir_resumo", lambda fatos: "Total de R$ 9.999,00.")

    texto = resumir.gerar_resumo(conexao)

    assert "9.999,00" not in texto
    assert "R$ 1.200,00" in texto