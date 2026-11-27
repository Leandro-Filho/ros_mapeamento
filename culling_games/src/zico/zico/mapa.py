def montar_mapa(celulas, linhas, colunas):
    """Transforma a lista achatada em dicionário {(linha, coluna): símbolo}."""
    mapa = {}
    for l in range(linhas):
        for c in range(colunas):
            mapa[(l, c)] = celulas[l * colunas + c]
    return mapa


def imprimir_mapa(mapa):
    """Desenha o mapa no terminal. Células desconhecidas aparecem como '?'."""
    ls = [l for l, c in mapa]
    cs = [c for l, c in mapa]
    for l in range(min(ls), max(ls) + 1):
        print(''.join(mapa.get((l, c), '?') for c in range(min(cs), max(cs) + 1)))


# Onde fica cada célula que o sensor enxerga, em relação ao robô
VIZINHAS = {
    'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1),
    'up_left': (-1, -1), 'up_right': (-1, 1),
    'down_left': (1, -1), 'down_right': (1, 1),
}


def anotar_sensores(mapa, posicao, sensores):
    """Registra no mapa o que o robô vê ao redor da posição em que está."""
    mapa[posicao] = 'f'  # se o robô está aqui, a célula é livre
    for nome, (dl, dc) in VIZINHAS.items():
        vizinha = (posicao[0] + dl, posicao[1] + dc)
        mapa[vizinha] = getattr(sensores, nome)  # igual a sensores.up, sensores.down...

def achar_fronteiras(mapa):
    """Células livres conhecidas que encostam em alguma célula desconhecida."""
    fronteiras = []
    for (l, c), simbolo in mapa.items():
        if simbolo != 'f':
            continue
        for dl, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (l + dl, c + dc) not in mapa:   # vizinha que o robô nunca viu
                fronteiras.append((l, c))
                break
    return fronteiras