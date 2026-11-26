import time
import rclpy
from .cliente import ClienteSimulador
from .mapa import montar_mapa, imprimir_mapa
from .planejamento import achar, a_estrela, rota_para_comandos

PAUSA = 0.05  # segundos entre um passo e outro, para dar tempo de ver


def main():
    rclpy.init()
    no = ClienteSimulador()

    # 1) Mapeamento: o mapa vem pronto do simulador
    resposta = no.pedir_mapa()
    linhas = int(resposta.occupancy_grid_shape[0])
    colunas = int(resposta.occupancy_grid_shape[1])
    mapa = montar_mapa(resposta.occupancy_grid_flattened, linhas, colunas)

    # 2) Posicionamento: início e alvo lidos do mapa
    inicio = achar(mapa, 'r')
    alvo = achar(mapa, 't')
    print(f'Robô em {inicio}, alvo em {alvo}')

    # 3) Planejamento: rota inteira calculada antes de andar
    rota = a_estrela(mapa, inicio, alvo)
    if rota is None:
        print('Não existe caminho até o alvo.')
    else:
        print(f'Rota com {len(rota) - 1} passos:')
        desenho = dict(mapa)
        for posicao in rota[1:-1]:
            desenho[posicao] = '*'
        imprimir_mapa(desenho)

        # 4) Execução: um comando por vez, conferindo a resposta
        comandos = rota_para_comandos(rota)
        chegou = True
        for comando, esperada in zip(comandos, rota[1:]):
            r = no.mover(comando)
            posicao = tuple(r.robot_pos.tolist())
            if not r.success or posicao != esperada:
                print(f'Falha no passo "{comando}": esperava {esperada}, robô em {posicao}')
                chegou = False
                break
            time.sleep(PAUSA)
        if chegou:
            print(f'Alvo alcançado em {len(comandos)} passos.')

    no.destroy_node()
    rclpy.shutdown()