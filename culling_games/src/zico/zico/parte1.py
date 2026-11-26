import rclpy
from .cliente import ClienteSimulador
from .mapa import montar_mapa, imprimir_mapa
from .planejamento import achar, a_estrela


def main():
    rclpy.init()
    no = ClienteSimulador()

    resposta = no.pedir_mapa()
    linhas = int(resposta.occupancy_grid_shape[0])
    colunas = int(resposta.occupancy_grid_shape[1])
    mapa = montar_mapa(resposta.occupancy_grid_flattened, linhas, colunas)
    inicio = achar(mapa, 'r')
    alvo = achar(mapa, 't')
    print(f'Robô em {inicio}, alvo em {alvo}')

    rota = a_estrela(mapa, inicio, alvo)
    if rota is None:
        print('Não existe caminho até o alvo.')
    else:
        print(f'Rota com {len(rota) - 1} passos:')
        desenho = dict(mapa)
        for posicao in rota[1:-1]:
            desenho[posicao] = '*'
        imprimir_mapa(desenho)

    no.destroy_node()
    rclpy.shutdown()