import logging
import re
from pathlib import Path

import httpx2
import pandas as pd
from google.genai import errors

from banco import conectar
from calcular import buscar_fora_do_padrao, calcular_totais, definir_periodos
from classificar import criar_cliente

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_RESUMO = RAIZ / "dados" / "saida" / "resumo.txt"


def em_reais(valor):
    """1234.5 vira R$ 1.234,50."""
    return "R$ " + f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))


def descrever(nome, atual, anterior):
    """Escreve uma linha com valor, variação e diferença."""
    if anterior == 0:
        return f"{nome}: {em_reais(atual)} (sem gasto no período anterior)"
    diferenca = atual - anterior
    direcao = "subiu" if diferenca >= 0 else "caiu"
    pct = f"{abs(diferenca / anterior) * 100:.1f}".replace(".", ",")
    return f"{nome}: {em_reais(atual)} ({direcao} {pct}%, diferença de {em_reais(abs(diferenca))})"


def montar_fatos(periodos, totais, fora_do_padrao):
    """Junta em texto os números já calculados pelo código."""
    inicio, fim, inicio_ant, fim_ant = (
        pd.Timestamp(periodos[chave]).strftime("%d/%m/%Y")
        for chave in ("inicio", "fim", "inicio_ant", "fim_ant")
    )
    linhas = [
        f"Período: {inicio} a {fim}, comparado com {inicio_ant} a {fim_ant}",
        descrever("Total", totais["atual"].sum(), totais["anterior"].sum()),
    ]
    for item in totais.itertuples():
        linhas.append(descrever(item.categoria, item.atual, item.anterior))

    if fora_do_padrao.empty:
        linhas.append("Fora do padrão: nenhum gasto")
    for gasto in fora_do_padrao.itertuples():
        vezes = f"{gasto.vezes_a_media:.1f}".replace(".", ",")
        linhas.append(
            f"Fora do padrão: {gasto.descricao_limpa} ({gasto.categoria}), "
            f"{em_reais(gasto.valor)}, {vezes} vezes a média da categoria"
        )
    return "\n".join(linhas)


def extrair_numeros(texto):
    """Acha todos os números do texto: 87.791,50, 66,9, 24..."""
    achados = re.findall(r"\d+(?:\.\d{3})*(?:,\d+)?", texto)
    return {numero.lstrip("0") or "0" for numero in achados}


def pedir_resumo(fatos):
    """Pede à IA um texto curto, usando só os fatos."""
    cliente, modelo = criar_cliente()
    prompt = f"""Escreva um resumo de gastos para o gestor de uma pequena fábrica.

Regras:
1. No máximo 3 frases curtas, em português simples, sem títulos nem listas.
2. Use somente os fatos abaixo. Copie os números exatamente como estão.
3. Não calcule, não arredonde e não conte nada.
4. Não invente causas nem recomendações.
5. Comece pelo total. Depois, cite só as duas maiores mudanças em R$ e os gastos fora do padrão.

Fatos:
{fatos}"""
    resposta = cliente.models.generate_content(model=modelo, contents=prompt)
    logging.info("Resumo: %s tokens no total", resposta.usage_metadata.total_token_count)
    return (resposta.text or "").strip()


def gerar_resumo(conexao):
    """Gera o resumo, confere os números e salva em arquivo."""
    periodos = definir_periodos(conexao)
    totais = calcular_totais(conexao, periodos)
    fatos = montar_fatos(periodos, totais, buscar_fora_do_padrao(conexao, periodos))

    try:
        texto = pedir_resumo(fatos)
        inventados = extrair_numeros(texto) - extrair_numeros(fatos)
    except (errors.APIError, httpx2.HTTPError) as erro:
        logging.error("IA indisponível, usando os fatos: %s", erro)
        texto = fatos
    else:
        if inventados or not texto:
            logging.warning("Resumo recusado. Números sem origem: %s", inventados)
            texto = fatos

    ARQUIVO_RESUMO.write_text(texto + "\n", encoding="utf-8")
    return texto


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    logging.getLogger("google_genai.models").setLevel(logging.WARNING)

    conexao = conectar()
    print(gerar_resumo(conexao))
    conexao.close()