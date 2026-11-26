import rclpy
from .cliente import ClienteSimulador
from .mapa import montar_mapa, imprimir_mapa


def main():
    rclpy.init()
    no = ClienteSimulador()

    resposta = no.pedir_mapa()
    linhas = int(resposta.occupancy_grid_shape[0])
    colunas = int(resposta.occupancy_grid_shape[1])
    mapa = montar_mapa(resposta.occupancy_grid_flattened, linhas, colunas)

    print(f'Mapa com {linhas} linhas, {colunas} colunas e {len(mapa)} células')
    imprimir_mapa(mapa)

    no.destroy_node()
    rclpy.shutdown()