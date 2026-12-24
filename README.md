# Consolidador de custos com IA

Pipeline em Python que junta arquivos CSV de gastos, classifica cada despesa com IA (Gemini), calcula totais e desvios com SQL e envia um resumo por e-mail. Os resultados aparecem em um painel no Power BI, e o n8n agenda a execução diária.

![Painel no Power BI](painel/painel.png)

> Todos os dados deste projeto são fictícios, gerados por código.

## O problema

Os gastos de uma empresa costumam chegar em vários arquivos, com formatos diferentes, erros de digitação e lançamentos repetidos. Organizar isso à mão toma tempo e facilita erros.

Este projeto simula esse cenário em uma pequena fábrica de autopeças e responde a uma pergunta:

**Quanto gastamos por categoria, por mês, e o que fugiu do padrão?**


## Tecnologias

| Tecnologia | Uso no projeto |
|---|---|
| Python e pandas | Leitura, limpeza e orquestração do pipeline |
| SQLite e SQL | Base de gastos, cache das categorias e cálculos |
| Gemini (`gemini-3.5-flash-lite`) | Classificação das despesas e redação do resumo |
| n8n | Agendamento e e-mails |
| Parquet | Entrega dos dados ao painel |
| Power BI e DAX | Painel e medidas |
| pytest | Testes automatizados |

## Resultados

Medidos com dados fictícios:

- **Limpeza:** 156 linhas viraram 150 gastos únicos, e 115 formas de escrever viraram 58 descrições.
- **Classificação:** a IA acertou 57 de 58 descrições (98,3%), em comparação com um gabarito.
- **Economia de tokens:** a primeira classificação usou 2 chamadas e 2.354 tokens. A segunda execução não fez nenhuma, por causa do cache.
- **Conferência:** o total do painel (R$ 218.908,44) é igual ao calculado pelo Python.
- **Testes:** 16 testes automatizados.

## Decisões técnicas

- **A IA não faz contas.** Ela classifica e redige. Todos os valores vêm do SQL e do Python.
- **A resposta da IA é validada.** Categoria fora da lista vira `Revisar`, e item sem resposta fica `Pendente` para a próxima execução.
- **O resumo é conferido.** Se o texto tiver um número que não estava nos dados enviados, ele é recusado, e o sistema usa a lista de fatos calculados.
- **Só descrições novas vão para a IA.** As já classificadas ficam guardadas no SQLite.
- **Um ID representa um único gasto.** Quando o ID se repete, vale o lançamento mais recente.
- **Um arquivo com problema não para os outros.** Ele vai para `dados/erro`, e o motivo fica no log.
- **A comparação usa os mesmos dias do mês anterior,** para não comparar um mês incompleto com um completo.
- **Fora do padrão** é o gasto acima de 2 vezes a média da sua categoria.

## Estrutura de pastas

```
consolidador-custos-ia/
├── dados/
│   ├── entrada/          # CSVs novos
│   ├── processados/      # CSVs já lidos
│   ├── erro/             # CSVs com problema
│   └── saida/            # resumo e arquivos Parquet
├── n8n/
│   └── consolidador_custos.json
├── painel/
│   ├── consolidador_custos.pbix
│   ├── painel.png
│   └── tema_roxo_escuro.json
├── src/
│   ├── pipeline.py       # executa todas as etapas
│   ├── gerar_dados.py    # cria os CSVs fictícios
│   ├── limpeza.py        # padroniza datas, valores e textos
│   ├── consolidar.py     # lê os CSVs e separa os com erro
│   ├── banco.py          # tabelas e gravação no SQLite
│   ├── classificar.py    # classifica as descrições com o Gemini
│   ├── avaliar.py        # mede os acertos da IA
│   ├── calcular.py       # totais, variação e desvios
│   ├── resumir.py        # gera e confere o resumo
│   ├── exportar.py       # gera os arquivos Parquet
│   └── testar_chave.py   # testa a conexão com o Gemini
├── tests/
├── .env.example
├── pytest.ini
└── requirements.txt
```

## Como executar

**Você precisa de:** Python (projeto feito na versão 3.14) e uma chave da API do Gemini. O n8n e o Power BI Desktop são opcionais.

Os comandos abaixo são para o Git Bash, no Windows.

**1. Baixe o projeto e instale as bibliotecas**

```bash
git clone https://github.com/Aluannna/consolidador-custos-ia.git
cd consolidador-custos-ia
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

No Linux ou no macOS, ative o ambiente com `source .venv/bin/activate`.

**2. Configure a chave**

```bash
cp .env.example .env
```

Abra o `.env`, preencha `GEMINI_API_KEY` e teste a conexão:

```bash
python src/testar_chave.py
```

**3. Gere os dados e rode o pipeline**

```bash
python src/gerar_dados.py
python src/pipeline.py
```

Cada execução de `gerar_dados.py` cria um CSV com 50 gastos e 2 linhas repetidas. O resumo fica em `dados/saida/resumo.txt`.

**4. Meça os acertos da IA e rode os testes**

```bash
python src/avaliar.py
python -m pytest
```

### Painel no Power BI (opcional)

1. Abra `painel/consolidador_custos.pbix`.
2. Em **Transformar dados → Configurações da fonte de dados**, aponte para os arquivos `gastos.parquet` e `resumo.parquet` da sua pasta `dados/saida`.
3. Clique em **Atualizar**.

### Automação no n8n (opcional)

O nó Execute Command vem bloqueado no n8n 2.x. Para liberar só ele, inicie o n8n assim:

```bash
export NODES_EXCLUDE='["n8n-nodes-base.localFileTrigger"]'
n8n start
```

Depois:

1. Importe `n8n/consolidador_custos.json`.
2. No nó **Rodar pipeline**, troque os caminhos pelos da sua máquina.
3. Nos nós de e-mail, conecte sua conta do Gmail e coloque o seu endereço.
4. Ative o fluxo. Ele está agendado para as 7h10.

## Limitações

- A execução agendada depende do computador ligado e do n8n aberto.
- A taxa de acerto foi medida com 58 descrições fictícias. Com dados reais, ela pode ser diferente.
- A conferência do resumo garante que os números existem nos dados, mas não que cada um foi associado à categoria certa.

## Melhorias futuras

- Conferir também se cada número do resumo está ligado à categoria certa.
- Criar uma tela para revisar as despesas marcadas como `Revisar`.
- Executar o pipeline na nuvem, sem depender de um computador ligado.
- Avaliar a classificação com uma amostra maior e mais variada.

