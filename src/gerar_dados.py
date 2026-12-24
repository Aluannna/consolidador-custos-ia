import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_ENTRADA = RAIZ / "dados" / "entrada"
ARQUIVO_GABARITO = RAIZ / "dados" / "gabarito.csv"

DESPESAS = {
    "Fornecedores": ["Pgto forn. ABC", "pagamento fornecedor abc", "NF materia-prima Aços Sul", "Compra parafusos lote 12", "Fornecedor tintas e solventes", "Pgto. embalagem papelão", "Aquisição borracha vedação", "nf mat prim acs sul", "Compra óleo de corte ind.", "emb ppelao pgto"],
    "Energia": ["Conta de luz", "Fatura energia elétrica", "CEMIG ref. mês", "Demanda contratada kWh", "Tarifa energia galpão 2", "Consumo elétrico turno noite", "Ajuste bandeira vermelha", "Energia subestação fábrica", "band vrmlh ajst", "cnt luz"],
    "Transporte": ["Frete entrega SP", "Uber visita cliente", "Combustível frota", "Pedágio caminhão", "Transp. cargas pesadas", "Abastecimento empilhadeira GLP", "Estacionamento visita técnica", "Frete aéreo peça urgente", "Diária motorista carreta", "estac vst tec"],
    "Manutenção": ["Conserto esteira 3", "Troca de óleo prensa", "Manut. preventiva ar cond.", "Reparo telhado galpão", "Manutenção portão automático", "Conserto válvula pneumática", "Revisão elétrica cabine prim.", "Substituição rolamentos motor", "cnsrt est 3", "mnt prev ar cnd"],
    "Serviços": ["Honorários contador", "Consultoria jurídica", "Limpeza terceirizada", "Licença software mensal", "Vigilância e segurança 24h", "Assinatura sistema ERP", "Auditoria qualidade ISO 9001", "Descarte resíduos industriais", "Suporte TI infraestrutura", "limp terc"],
    "Outros": ["Brindes evento", "Café e água escritório", "Taxa cartório", "Coroa de flores", "Confraternização fim de ano", "Material de papelaria geral", "Associação sindical patronal", "Despesa pequena caixa", "confr fim ano", "brnd evt"],
}

CENTROS_CUSTO = ["Produção", "Administrativo", "Logística", "Comercial"]


def criar_lancamento(numero):
    """Cria um gasto fictício, ainda limpo, com a categoria certa."""
    categoria = random.choice(list(DESPESAS))
    dias_atras = random.randint(0, 90)

    return {
        "id_lancamento": f"LAN-{numero:06d}",
        "data": date.today() - timedelta(days=dias_atras),
        "descricao": random.choice(DESPESAS[categoria]),
        "centro_custo": random.choice(CENTROS_CUSTO),
        "valor": round(random.uniform(50, 3000), 2),
        "categoria": categoria,
    }

def baguncar_texto(texto):
    """Simula pessoas diferentes digitando a mesma descrição."""
    return random.choice([texto, texto.upper(), texto.lower(), f"  {texto} "])


def formatar_linha(lancamento, formato_br):
    """Prepara a linha do CSV, sem a categoria."""
    data = lancamento["data"]
    valor = lancamento["valor"]

    if formato_br:
        data_texto = data.strftime("%d/%m/%Y")
        valor_texto = f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))
    else:
        data_texto = data.isoformat()
        valor_texto = f"{valor:.2f}"

    return {
        "id_lancamento": lancamento["id_lancamento"],
        "data": data_texto,
        "descricao": baguncar_texto(lancamento["descricao"]),
        "centro_custo": lancamento["centro_custo"],
        "valor": valor_texto,
    }

def proximo_numero():
    """Continua a numeração de onde a última execução parou."""
    if not ARQUIVO_GABARITO.exists():
        return 1
    with ARQUIVO_GABARITO.open(encoding="utf-8") as arquivo:
        return len(arquivo.readlines())


def salvar_gabarito(lancamentos):
    """Acrescenta as respostas certas ao gabarito."""
    arquivo_novo = not ARQUIVO_GABARITO.exists()
    with ARQUIVO_GABARITO.open("a", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        if arquivo_novo:
            escritor.writerow(["id_lancamento", "categoria"])
        for item in lancamentos:
            escritor.writerow([item["id_lancamento"], item["categoria"]])


def salvar_csv(linhas, formato_br):
    """Salva o CSV de entrada, com ; ou , como separador."""
    momento = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    caminho = PASTA_ENTRADA / f"gastos_{momento}.csv"
    separador = ";" if formato_br else ","
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=linhas[0].keys(), delimiter=separador)
        escritor.writeheader()
        escritor.writerows(linhas)
    return caminho


def main():
    inicio = proximo_numero()
    lancamentos = [criar_lancamento(inicio + i) for i in range(50)]

    for item in random.sample(lancamentos, 2):
        item["valor"] = round(item["valor"] * 6, 2)  # gastos fora do padrão

    formato_br = random.choice([True, False])
    linhas = [formatar_linha(item, formato_br) for item in lancamentos]
    linhas += random.sample(linhas, 2)  # duplicatas de propósito

    salvar_gabarito(lancamentos)
    caminho = salvar_csv(linhas, formato_br)
    print(f"Criado: {caminho.name} com {len(linhas)} linhas")



if __name__ == "__main__":
    main()