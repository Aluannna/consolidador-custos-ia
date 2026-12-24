import pandas as pd

from banco import conectar

TOTAIS_POR_CATEGORIA = """
SELECT
    COALESCE(c.categoria, 'Pendente') AS categoria,
    SUM(CASE WHEN g.data BETWEEN :inicio AND :fim THEN g.valor ELSE 0 END) AS atual,
    SUM(CASE WHEN g.data BETWEEN :inicio_ant AND :fim_ant THEN g.valor ELSE 0 END) AS anterior
FROM gastos g
LEFT JOIN categorias c ON c.descricao_limpa = g.descricao_limpa
GROUP BY 1
ORDER BY atual DESC
"""

LIMITE_FORA_DO_PADRAO = 2

GASTOS_FORA_DO_PADRAO = """
WITH com_media AS (
    SELECT
        g.id_lancamento, g.data, g.descricao_limpa, c.categoria, g.valor,
        AVG(g.valor) OVER (PARTITION BY c.categoria) AS media_categoria
    FROM gastos g
    JOIN categorias c ON c.descricao_limpa = g.descricao_limpa
)
SELECT *, valor / media_categoria AS vezes_a_media
FROM com_media
WHERE valor > :limite * media_categoria
  AND data BETWEEN :inicio AND :fim
ORDER BY valor DESC
"""

def definir_periodos(conexao):
    """Compara o mês atual com os mesmos dias do mês anterior."""
    ultima_data = conexao.execute("SELECT MAX(data) FROM gastos").fetchone()[0]
    if ultima_data is None:
        raise ValueError("A base está vazia")

    fim = pd.Timestamp(ultima_data)
    inicio = fim.replace(day=1)
    um_mes = pd.DateOffset(months=1)

    return {
        "inicio": inicio.strftime("%Y-%m-%d"),
        "fim": fim.strftime("%Y-%m-%d"),
        "inicio_ant": (inicio - um_mes).strftime("%Y-%m-%d"),
        "fim_ant": (fim - um_mes).strftime("%Y-%m-%d"),
    }


def calcular_totais(conexao, periodos):
    """Soma por categoria e calcula a variação em %."""
    totais = pd.read_sql_query(TOTAIS_POR_CATEGORIA, conexao, params=periodos)
    anterior = totais["anterior"].where(totais["anterior"] > 0)
    totais["variacao_pct"] = (totais["atual"] / anterior - 1) * 100
    return totais.round({"atual": 2, "anterior": 2, "variacao_pct": 1})


def buscar_fora_do_padrao(conexao, periodos):
    """Lista os gastos do período acima de 2 vezes a média da categoria."""
    parametros = {
        "inicio": periodos["inicio"],
        "fim": periodos["fim"],
        "limite": LIMITE_FORA_DO_PADRAO,
    }
    gastos = pd.read_sql_query(GASTOS_FORA_DO_PADRAO, conexao, params=parametros)
    return gastos.round({"media_categoria": 2, "vezes_a_media": 1})


if __name__ == "__main__":
    conexao = conectar()
    periodos = definir_periodos(conexao)
    totais = calcular_totais(conexao, periodos)
    fora_do_padrao = buscar_fora_do_padrao(conexao, periodos)
    conexao.close()

    print(totais.to_string(index=False))
    print("Total atual:", round(totais["atual"].sum(), 2))
    print("\nFora do padrão:", len(fora_do_padrao))
    print(fora_do_padrao.to_string(index=False))