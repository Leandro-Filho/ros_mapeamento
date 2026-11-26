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