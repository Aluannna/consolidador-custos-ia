import json
import logging
import sys
from contextlib import closing

from banco import conectar
from classificar import classificar_novas
from consolidar import configurar_log, consolidar
from exportar import exportar
from resumir import gerar_resumo


def executar():
    """Roda tudo em ordem e devolve o resultado da execução."""
    with closing(conectar()) as conexao:
        arquivos = consolidar(conexao)
        classificadas = classificar_novas(conexao)

        if arquivos["lidos"] == 0 and classificadas == 0:
            return {"status": "sem_novidade", "arquivos": arquivos, "resumo": ""}

        resumo = gerar_resumo(conexao)
        exportar(conexao, resumo)
        return {"status": "atualizado", "arquivos": arquivos, "resumo": resumo}


def main():
    configurar_log()
    logging.info("Início da execução")
    try:
        resultado = executar()
    except (Exception, SystemExit) as erro:
        logging.exception("A execução falhou")
        print(json.dumps({"status": "erro", "mensagem": str(erro)}))
        return 1

    logging.info("Fim da execução: %s", resultado["status"])
    print(json.dumps(resultado))
    return 0


if __name__ == "__main__":
    sys.exit(main())