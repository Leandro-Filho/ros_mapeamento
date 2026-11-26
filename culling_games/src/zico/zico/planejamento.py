import heapq

PAREDE = 'b'
MOVIMENTOS = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}


def achar(mapa, simbolo):
    """Devolve a posição (linha, coluna) da célula com o símbolo."""
    for posicao, valor in mapa.items():
        if valor == simbolo:
            return posicao
    return None


def distancia_manhattan(a, b):
    """Palpite do A*: passos até o alvo se não existisse nenhuma parede."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_estrela(mapa, inicio, alvo):
    """Devolve a menor rota [inicio, ..., alvo], ou None se não houver caminho."""
    # Cada item da fila é (f, g, posição), com f = g + palpite
    fila = [(distancia_manhattan(inicio, alvo), 0, inicio)]
    custo = {inicio: 0}       # g: passos já dados até cada célula
    veio_de = {inicio: None}  # de qual célula cheguei em cada célula
    visitadas = set()

    while fila:
        _, g, atual = heapq.heappop(fila)   # tira a célula de menor f
        if atual in visitadas:
            continue
        visitadas.add(atual)

        if atual == alvo:
            return reconstruir(veio_de, alvo)

        for dl, dc in MOVIMENTOS.values():
            vizinho = (atual[0] + dl, atual[1] + dc)
            if mapa.get(vizinho, PAREDE) == PAREDE:
                continue                    # parede ou fora do mapa
            novo_g = g + 1
            if novo_g < custo.get(vizinho, float('inf')):
                custo[vizinho] = novo_g
                veio_de[vizinho] = atual
                f = novo_g + distancia_manhattan(vizinho, alvo)
                heapq.heappush(fila, (f, novo_g, vizinho))

    return None  # a fila esvaziou sem chegar ao alvo


def reconstruir(veio_de, alvo):
    """Volta do alvo até o início seguindo 'veio_de' e inverte a lista."""
    rota = []
    posicao = alvo
    while posicao is not None:
        rota.append(posicao)
        posicao = veio_de[posicao]
    rota.reverse()
    return rota

def rota_para_comandos(rota):
    """Converte posições consecutivas em comandos 'up', 'down', 'left', 'right'."""
    nomes = {delta: nome for nome, delta in MOVIMENTOS.items()}
    comandos = []
    for (l1, c1), (l2, c2) in zip(rota, rota[1:]):
        comandos.append(nomes[(l2 - l1, c2 - c1)])
    return comandos