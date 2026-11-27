import rclpy
from .cliente import ClienteSimulador
from .mapa import achar_fronteiras, anotar_sensores, imprimir_mapa, montar_mapa
from .planejamento import MOVIMENTOS, a_estrela, rota_para_comandos

DIRECOES = ('up', 'down', 'left', 'right')


def localizar(no, sensores):
    """Descobre onde o robô e o alvo estão, sem usar o mapa.

    Manda o robô andar contra uma parede. O movimento falha e ele não sai do
    lugar, mas a resposta do serviço traz a posição dele e a do alvo.
    """
    contra_parede = [d for d in DIRECOES if getattr(sensores, d) == 'b']
    sem_alvo = [d for d in DIRECOES if getattr(sensores, d) != 't']
    direcao = (contra_parede or sem_alvo)[0]
    r = no.mover(direcao)
    return tuple(r.robot_pos.tolist()), tuple(r.target_pos.tolist())


def andar(no, posicao, direcao):
    """Anda uma célula e devolve a nova posição, conferindo as duas fontes."""
    r = no.mover(direcao)

    # Fonte 1, odometria: o robô calcula sozinho onde deve estar
    if r.success:
        dl, dc = MOVIMENTOS[direcao]
        calculada = (posicao[0] + dl, posicao[1] + dc)
    else:
        calculada = posicao  # movimento recusado: continua no mesmo lugar

    # Fonte 2: a posição informada pelo simulador
    informada = tuple(r.robot_pos.tolist())

    if calculada != informada:
        raise RuntimeError(f'Posição calculada {calculada} diferente da informada {informada}')
    return calculada


def rota_ate_fronteira(mapa, posicao, alvo):
    """Rota até a fronteira mais próxima, ou None se não sobrou nenhuma."""
    mapa_sem_alvo = dict(mapa)
    mapa_sem_alvo[alvo] = 'b'  # explorando, o alvo é tratado como parede
    melhor = None
    for fronteira in achar_fronteiras(mapa):
        rota = a_estrela(mapa_sem_alvo, posicao, fronteira)
        if rota is not None and (melhor is None or len(rota) < len(melhor)):
            melhor = rota
    return melhor


def explorar(no, mapa, posicao, alvo):
    """Anda pelo labirinto até não existir mais fronteira. Devolve a posição final."""
    passos = 0
    leituras = 0
    while True:
        # 1) Olha em volta e anota
        anotar_sensores(mapa, posicao, no.ler_sensores())
        leituras += 1

        # 2) Decide para onde ir
        rota = rota_ate_fronteira(mapa, posicao, alvo)
        if rota is None:
            break  # não há mais nada desconhecido que seja alcançável

        # 3) Vai até lá
        for comando, esperada in zip(rota_para_comandos(rota), rota[1:]):
            posicao = andar(no, posicao, comando)
            passos += 1
            if posicao != esperada:
                # Bateu onde o mapa dizia estar livre: corrige e replaneja
                mapa[esperada] = 'b'
                break

    print(f'Exploração concluída: {passos} passos, {leituras} leituras, '
          f'{len(mapa)} células conhecidas')
    return posicao


def comprovar(no, mapa, inicio, alvo):
    """Confere o mapa construído contra o mapa real e devolve a rota até o alvo.

    O /get_map só é chamado AQUI, depois que a exploração terminou. Ele serve
    de gabarito para a conferência e não ajudou a construir o mapa.
    """
    resposta = no.pedir_mapa()
    linhas = int(resposta.occupancy_grid_shape[0])
    colunas = int(resposta.occupancy_grid_shape[1])
    real = montar_mapa(resposta.occupancy_grid_flattened, linhas, colunas)

    # 1) Os mapas, célula a célula
    diferentes = 0
    for posicao, simbolo in mapa.items():
        verdade = real[posicao]
        if verdade == 'r':
            verdade = 'f'  # onde o robô está agora é uma célula livre
        if simbolo != verdade:
            diferentes += 1
    print(f'Células conhecidas: {len(mapa)} de {len(real)} | diferentes do real: {diferentes}')

    # 2) As rotas: o mesmo A*, do mesmo início ao mesmo alvo, nos dois mapas
    rota = a_estrela(mapa, inicio, alvo)
    rota_real = a_estrela(real, inicio, alvo)
    print(f'Rota no mapa construído: {len(rota) - 1} passos')
    print(f'Rota no mapa real:       {len(rota_real) - 1} passos')
    if rota == rota_real:
        print('COMPROVADO: as duas rotas são idênticas, célula a célula.')
    else:
        print('ATENÇÃO: as rotas são diferentes.')
    return rota


def seguir(no, posicao, rota):
    """Percorre uma rota já planejada e devolve a posição final."""
    for comando in rota_para_comandos(rota):
        posicao = andar(no, posicao, comando)
    return posicao


def main():
    rclpy.init()
    no = ClienteSimulador()

    # Posicionamento inicial: vem do simulador
    inicio, alvo = localizar(no, no.ler_sensores())
    print(f'Robô em {inicio}, alvo em {alvo}')

    # Mapeamento: o mapa começa vazio e é construído só com os sensores
    mapa = {}
    posicao = explorar(no, mapa, inicio, alvo)

    desenho = dict(mapa)
    desenho[posicao] = 'r'
    imprimir_mapa(desenho)

    # Comprovação: o mapa construído reproduz a rota da Parte 1?
    rota = comprovar(no, mapa, inicio, alvo)

    # Demonstração: volta ao início usando o próprio mapa e refaz a rota
    mapa_sem_alvo = dict(mapa)
    mapa_sem_alvo[alvo] = 'b'
    posicao = seguir(no, posicao, a_estrela(mapa_sem_alvo, posicao, inicio))
    print(f'De volta ao início {posicao}. Executando a rota...')
    posicao = seguir(no, posicao, rota)
    if posicao == alvo:
        print(f'Alvo alcançado em {len(rota) - 1} passos, usando só o mapa construído.')

    no.destroy_node()
    rclpy.shutdown()