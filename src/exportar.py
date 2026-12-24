import logging

import pandas as pd

from banco import conectar
from calcular import LIMITE_FORA_DO_PADRAO, definir_periodos
from resumir import ARQUIVO_RESUMO, RAIZ

PASTA_SAIDA = RAIZ / "dados" / "saida"

GASTOS_DO_PAINEL = """
SELECT
    g.id_lancamento,
    g.data,
    g.descricao_limpa AS descricao,
    g.centro_custo,
    COALESCE(c.categoria, 'Pendente') AS categoria,
    g.valor,
    g.valor / AVG(g.valor) OVER (PARTITION BY c.categoria) AS vezes_a_media,
    CASE
        WHEN g.data BETWEEN :inicio AND :fim THEN 'Atual'
        WHEN g.data BETWEEN :inicio_ant AND :fim_ant THEN 'Anterior'
        ELSE 'Fora da comparação'
    END AS periodo
FROM gastos g
LEFT JOIN categorias c ON c.descricao_limpa = g.descricao_limpa
"""


def exportar(conexao, resumo, pasta=PASTA_SAIDA):
    """Salva em Parquet as duas tabelas que o Power BI lê."""
    gastos = pd.read_sql_query(GASTOS_DO_PAINEL, conexao, params=definir_periodos(conexao))
    gastos["data"] = pd.to_datetime(gastos["data"])
    gastos["fora_do_padrao"] = gastos["vezes_a_media"] > LIMITE_FORA_DO_PADRAO
    gastos.to_parquet(pasta / "gastos.parquet", index=False)

    agora = pd.Timestamp.now().floor("s")
    tabela_resumo = pd.DataFrame([{"resumo": resumo, "atualizado_em": agora}])
    tabela_resumo.to_parquet(pasta / "resumo.parquet", index=False)

    logging.info("Painel: %s gastos exportados", len(gastos))
    return gastos


if __name__ == "__main__":
    conexao = conectar()
    gastos = exportar(conexao, ARQUIVO_RESUMO.read_text(encoding="utf-8").strip())
    conexao.close()

    print("Gastos exportados:", len(gastos))
    print(gastos.groupby("periodo")["valor"].sum().round(2))
    print("Fora do padrão:", int(gastos["fora_do_padrao"].sum()))