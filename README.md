# Analisador de Ciclos de Reatribuição de Vagas

Este script Python analisa reatribuições de vagas de estacionamento entre apartamentos, identificando ciclos de dependência e sequências que precisam ser executadas em ordem específica.

## Funcionalidade

O script resolve o problema de reatribuição de vagas quando múltiplos apartamentos precisam trocar de vagas simultaneamente. Ele identifica:

- **Ciclos**: Grupos de apartamentos que dependem uns dos outros em uma cadeia circular
- **Sequências**: Cadeias lineares de dependências que podem ser resolvidas em ordem
- **Problemas de consistência**: Vagas duplicadas, apartamentos ou vagas faltantes

## Uso

```bash
python parking_cycles.py <arquivo_json> [--check]
```

### Parâmetros

- `arquivo_json`: Arquivo JSON contendo os mapeamentos anterior e atual
- `--check`: (Opcional) Verifica consistência dos dados e mostra diferenças

## Formato do Arquivo JSON

O arquivo deve conter dois objetos: `previous` (atribuição anterior) e `current` (atribuição atual).

```json
{
  "previous": {
    "apartamento": vaga,
    ...
  },
  "current": {
    "apartamento": vaga,
    ...
  }
}
```

## Exemplos

### Exemplo 1: Dados Consistentes (`parking_mappings.json`)

**Entrada:**
```json
{
  "previous": {
    "1": 10,
    "2": 20,
    "3": 30,
    "4": 40,
    "5": 50
  },
  "current": {
    "1": 20,
    "2": 10,
    "3": 50,
    "4": 30,
    "5": 40
  }
}
```

**Comando:**
```bash
python parking_cycles.py parking_mappings.json
```

**Saída:**
```
Grafo de Dependências:
Apartamento 1 deve aguardar apartamento 2
Apartamento 2 deve aguardar apartamento 1
Apartamento 3 deve aguardar apartamento 5
Apartamento 4 deve aguardar apartamento 3
Apartamento 5 deve aguardar apartamento 4

Encontrados 2 ciclos:
Ciclo 1: 1 → 2 → 1
Ciclo 2: 3 → 5 → 4 → 3

Sequências não-cíclicas (0):
```

**Interpretação:**
- Apartamentos 1 e 2 formam um ciclo simples (trocam vagas entre si)
- Apartamentos 3, 4 e 5 formam um ciclo triplo
- Todos os movimentos requerem coordenação simultânea

### Exemplo 2: Dados com Problemas (`parking_mappings_error.json`)

**Entrada:**
```json
{
  "previous": {
    "1": 10,
    "2": 20,
    "3": 30,
    "4": 70,
    "5": 50
  },
  "current": {
    "1": 20,
    "2": 10,
    "3": 50,
    "4": 30,
    "5": 30
  }
}
```

**Comando para verificar consistência:**
```bash
python parking_cycles.py parking_mappings_error.json --check
```

**Saída:**
```
Problemas de consistência dos dados:
- Vagas duplicadas na atribuição atual: [30]
- Vagas removidas: [70]

Mudanças: 5 apartamentos
  1: 10 → 20
  2: 20 → 10
  3: 30 → 50
  4: 70 → 30
  5: 50 → 30

Sem mudança: 0 apartamentos
```

**Comando para análise de ciclos:**
```bash
python parking_cycles.py parking_mappings_error.json
```

**Saída:**
```
Grafo de Dependências:
Apartamento 1 deve aguardar apartamento 2
Apartamento 2 deve aguardar apartamento 1
Apartamento 3 deve aguardar apartamento 5
Apartamento 4 deve aguardar apartamento 3
Apartamento 5 deve aguardar apartamento 3

Encontrados 2 ciclos:
Ciclo 1: 1 → 2 → 1
Ciclo 2: 3 → 5 → 3

Sequências não-cíclicas (1):
Sequência 1: 4 → 3 → 5
```

**Interpretação:**
- Existem problemas: vaga 30 está duplicada e vaga 70 foi removida
- Apartamentos 1 e 2 ainda formam um ciclo
- Apartamentos 3 e 5 formam um ciclo menor
- Apartamento 4 inicia uma sequência que eventualmente leva ao ciclo 3→5

## Como Interpretar os Resultados

### Grafo de Dependências
Mostra quais apartamentos devem aguardar outros antes de fazer sua mudança.

### Ciclos
Grupos que precisam coordenar mudanças simultâneas. Todos os apartamentos em um ciclo devem mover-se ao mesmo tempo.

### Sequências Não-cíclicas
Podem ser resolvidas em ordem linear, começando pelo primeiro apartamento da sequência.

## Algoritmo

1. **Construção do Grafo**: Para cada apartamento, identifica de quem ele depende (quem atualmente ocupa sua vaga desejada)
2. **Detecção de Ciclos**: Usa busca em profundidade (DFS) para encontrar ciclos
3. **Identificação de Sequências**: Encontra cadeias lineares de dependências
4. **Verificação de Consistência**: Valida duplicatas e diferenças entre atribuições

## Requisitos

- Python 3.x
- Módulos padrão: `json`, `argparse`