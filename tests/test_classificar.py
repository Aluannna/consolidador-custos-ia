import classificar
from banco import buscar_sem_categoria, conectar, salvar_gastos
from test_banco import criar_lote


def test_categoria_inventada_vira_revisar():
    resposta = [{"numero": 1, "categoria": "Alimentação"}]
    assert classificar.validar(resposta, ["cafe"]) == {"cafe": "Revisar"}


def test_item_sem_resposta_fica_pendente():
    assert classificar.validar([], ["cafe"]) == {"cafe": "Pendente"}


def test_item_que_nao_existe_e_ignorado():
    resposta = [{"numero": 9, "categoria": "Outros"}]
    assert classificar.validar(resposta, ["cafe"]) == {"cafe": "Pendente"}


def test_cache_evita_perguntar_duas_vezes(monkeypatch):
    chamadas = []

    def ia_falsa(descricoes):
        chamadas.append(descricoes)
        return {descricao: "Energia" for descricao in descricoes}

    monkeypatch.setattr(classificar, "classificar", ia_falsa)
    conexao = conectar(":memory:")
    salvar_gastos(conexao, criar_lote(100.0))

    classificar.classificar_novas(conexao)
    classificar.classificar_novas(conexao)

    assert chamadas == [["conta de luz"]]
    assert buscar_sem_categoria(conexao) == []
    conexao.close()