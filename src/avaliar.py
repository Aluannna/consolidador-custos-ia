from pathlib import Path

import pandas as pd

from banco import conectar

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_GABARITO = RAIZ / "dados" / "gabarito.csv"

BUSCAR_CLASSIFICADOS = """
SELECT g.id_lancamento, g.descricao_limpa, c.categoria AS resposta_ia
FROM gastos g
JOIN categorias c ON c.descricao_limpa = g.descricao_limpa
"""


def avaliar(classificados, gabarito):
    """Compara a IA com o gabarito, contando cada descrição uma vez."""
    tabela = classificados.merge(gabarito, on="id_lancamento")
    tabela = tabela.drop_duplicates("descricao_limpa")

    acertou = tabela["resposta_ia"] == tabela["categoria"]
    revisar = tabela["resposta_ia"] == "Revisar"

    return {
        "total": len(tabela),
        "acertos": int(acertou.sum()),
        "revisar": int(revisar.sum()),
        "erros": tabela[~acertou & ~revisar],
    }


if __name__ == "__main__":
    conexao = conectar()
    classificados = pd.read_sql_query(BUSCAR_CLASSIFICADOS, conexao)
    conexao.close()

    resultado = avaliar(classificados, pd.read_csv(ARQUIVO_GABARITO))
    total = resultado["total"]
    if total == 0:
        raise SystemExit("Nada para avaliar. Rode antes: python src/classificar.py")

    print(f"Acertos: {resultado['acertos']} de {total} ({resultado['acertos'] / total:.1%})")
    print(f"Revisar: {resultado['revisar']}")
    print(f"Erros:   {len(resultado['erros'])}")
    for erro in resultado["erros"].itertuples():
        print(f"  {erro.descricao_limpa}: IA disse {erro.resposta_ia}, certo é {erro.categoria}")