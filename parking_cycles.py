#!/usr/bin/env python
import json
import argparse

def find_parking_cycles(previous, current):
    # Criar mapeamento reverso: vaga -> apartamento para atribuição anterior
    spot_to_apt_prev = {spot: apt for apt, spot in previous.items()}
    
    # Construir grafo de dependências
    graph = {}
    for apt, new_spot in current.items():
        old_owner = spot_to_apt_prev.get(new_spot)
        if old_owner and old_owner != apt:
            graph[apt] = old_owner
    
    # Encontrar ciclos usando DFS
    visited = set()
    cycles = []
    in_cycle = set()
    
    def dfs(node, path):
        if node in path:
            cycle_start = path.index(node)
            cycle = path[cycle_start:]
            cycles.append(cycle)
            in_cycle.update(cycle)
            return
        if node in visited or node not in graph:
            return
        
        visited.add(node)
        dfs(graph[node], path + [node])
    
    for apt in graph:
        if apt not in visited:
            dfs(apt, [])
    
    # Encontrar não-ciclos (apartamentos com dependências mas não em ciclos)
    non_cycles = [apt for apt in graph if apt not in in_cycle]
    
    # Construir sequências para não-ciclos (apenas sequências raiz)
    sequences = []
    in_sequence = set()
    for apt in non_cycles:
        if apt not in in_sequence:
            sequence = []
            current = apt
            seen = set()
            while current in graph and current not in seen:
                sequence.append(current)
                seen.add(current)
                current = graph[current]
            sequences.append(sequence)
            in_sequence.update(sequence)
    
    return cycles, graph, non_cycles, sequences

def check_data_consistency(previous, current):
    issues = []
    
    # Verificar vagas duplicadas em cada atribuição
    prev_spots = list(previous.values())
    prev_duplicates = [spot for spot in set(prev_spots) if prev_spots.count(spot) > 1]
    if prev_duplicates:
        issues.append(f"Vagas duplicadas na atribuição anterior: {sorted(prev_duplicates)}")
    
    curr_spots = list(current.values())
    curr_duplicates = [spot for spot in set(curr_spots) if curr_spots.count(spot) > 1]
    if curr_duplicates:
        issues.append(f"Vagas duplicadas na atribuição atual: {sorted(curr_duplicates)}")
    
    # Verificar se os mesmos apartamentos existem em ambos
    prev_apts = set(previous.keys())
    curr_apts = set(current.keys())
    if prev_apts != curr_apts:
        missing_prev = curr_apts - prev_apts
        missing_curr = prev_apts - curr_apts
        if missing_prev:
            issues.append(f"Apartamentos na atual mas não na anterior: {sorted(missing_prev)}")
        if missing_curr:
            issues.append(f"Apartamentos na anterior mas não na atual: {sorted(missing_curr)}")
    
    # Verificar se as mesmas vagas são usadas em ambos
    prev_spots_set = set(prev_spots)
    curr_spots_set = set(curr_spots)
    if prev_spots_set != curr_spots_set:
        new_spots = curr_spots_set - prev_spots_set
        removed_spots = prev_spots_set - curr_spots_set
        if new_spots:
            issues.append(f"Novas vagas: {sorted(new_spots)}")
        if removed_spots:
            issues.append(f"Vagas removidas: {sorted(removed_spots)}")
    
    return issues

def find_differences(previous, current):
    changes = []
    unchanged = []
    
    for apt in set(previous.keys()) | set(current.keys()):
        prev_spot = previous.get(apt)
        curr_spot = current.get(apt)
        
        if prev_spot != curr_spot:
            changes.append((apt, prev_spot, curr_spot))
        else:
            unchanged.append((apt, prev_spot))
    
    return changes, unchanged

def main():
    parser = argparse.ArgumentParser(description='Analisar ciclos de reatribuição de vagas')
    parser.add_argument('json_file', help='Arquivo JSON contendo mapeamentos de vagas anterior e atual')
    parser.add_argument('--check', action='store_true', help='Verificar consistência dos dados e mostrar diferenças')
    
    args = parser.parse_args()
    
    with open(args.json_file, 'r') as f:
        data = json.load(f)
    
    previous = data['previous']
    current = data['current']
    
    if args.check:
        issues = check_data_consistency(previous, current)
        if issues:
            print("Problemas de consistência dos dados:")
            for issue in issues:
                print(f"- {issue}")
            print()
        else:
            print("Consistência dos dados: OK\n")
        
        changes, unchanged = find_differences(previous, current)
        print(f"Mudanças: {len(changes)} apartamentos")
        for apt, prev_spot, curr_spot in sorted(changes, key=lambda x: int(x[0])):
            print(f"  {apt}: {prev_spot} → {curr_spot}")
        print(f"\nSem mudança: {len(unchanged)} apartamentos")
        for apt, spot in sorted(unchanged, key=lambda x: int(x[0])):
            print(f"  {apt}: {spot}")
        return
    
    cycles, graph, non_cycles, sequences = find_parking_cycles(previous, current)
    
    print("Grafo de Dependências:")
    for apt, depends_on in graph.items():
        print(f"Apartamento {apt} deve aguardar apartamento {depends_on}")
    
    print(f"\nEncontrados {len(cycles)} ciclos:")
    for i, cycle in enumerate(cycles, 1):
        print(f"Ciclo {i}: {' → '.join(cycle)} → {cycle[0]}")
    
    print(f"\nSequências não-cíclicas ({len(sequences)}):")
    for i, sequence in enumerate(sequences, 1):
        print(f"Sequência {i}: {' → '.join(sequence)}")

if __name__ == "__main__":
    main()
