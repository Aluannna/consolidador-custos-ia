import csv
import logging
from datetime import datetime
from pathlib import Path

from banco import salvar_gastos
from limpeza import PASTA_ENTRADA, ler_csv, limpar

RAIZ = Path(__file__).resolve().parent.parent
PASTA_PROCESSADOS = RAIZ / "dados" / "processados"
PASTA_ERRO = RAIZ / "dados" / "erro"
PASTA_LOGS = RAIZ / "logs"


def configurar_log():
    """Mostra as mensagens no terminal e guarda em logs/pipeline.log."""
    PASTA_LOGS.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(PASTA_LOGS / "pipeline.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
    logging.getLogger("httpx2").setLevel(logging.WARNING)
    logging.getLogger("google_genai.models").setLevel(logging.WARNING)


def mover(caminho, pasta):
    """Move o arquivo sem apagar outro que tenha o mesmo nome."""
    destino = pasta / caminho.name
    if destino.exists():
        momento = datetime.now().strftime("%Y%m%d%H%M%S%f")
        destino = pasta / f"{caminho.stem}_{momento}{caminho.suffix}"
    caminho.rename(destino)


def consolidar(conexao):
    """Processa cada CSV novo. Arquivo quebrado não para os outros."""
    contagem = {"lidos": 0, "com_erro": 0}
    arquivos = sorted(PASTA_ENTRADA.glob("*.csv"))
    if not arquivos:
        logging.info("Nenhum arquivo novo")

    for caminho in arquivos:
        try:
            tabela = limpar(ler_csv(caminho))
        except (ValueError, csv.Error) as erro:
            logging.error("%s foi para a pasta erro: %s", caminho.name, erro)
            mover(caminho, PASTA_ERRO)
            contagem["com_erro"] += 1
            continue

        resultado = salvar_gastos(conexao, tabela)
        mover(caminho, PASTA_PROCESSADOS)
        contagem["lidos"] += 1
        logging.info("%s: %s", caminho.name, resultado)

    return contagem

