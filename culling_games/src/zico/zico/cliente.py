import time

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from cg_interfaces.msg import RobotSensors
from cg_interfaces.srv import GetMap, MoveCmd


class ClienteSimulador(Node):
    def __init__(self):
        super().__init__('zico')
        # Serviços: pergunta e resposta
        self.cliente_mover = self.create_client(MoveCmd, '/move_command')
        self.cliente_mapa = self.create_client(GetMap, '/get_map')
        for cliente in (self.cliente_mover, self.cliente_mapa):
            while not cliente.wait_for_service(timeout_sec=1.0):
                self.get_logger().info('Esperando o simulador...')

        # Tópico: o simulador publica os sensores sem parar e nós assinamos
        self.sensores = None
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.create_subscription(
            RobotSensors, '/culling_games/robot_sensors', self.receber_sensores, qos)

    def chamar(self, cliente, pedido):
        futuro = cliente.call_async(pedido)
        rclpy.spin_until_future_complete(self, futuro)
        return futuro.result()

    def mover(self, direcao):
        pedido = MoveCmd.Request()
        pedido.direction = direcao
        return self.chamar(self.cliente_mover, pedido)

    def pedir_mapa(self):
        return self.chamar(self.cliente_mapa, GetMap.Request())

    def receber_sensores(self, mensagem):
        """Chamada pelo ROS toda vez que chega uma leitura nova."""
        self.sensores = mensagem

    def ler_sensores(self):
        """Devolve uma leitura garantidamente nova dos sensores."""
        # 1) Joga fora o que chegar nos próximos 30 ms: pode ser leitura
        #    antiga, publicada antes do último movimento.
        fim = time.time() + 0.03
        while time.time() < fim:
            rclpy.spin_once(self, timeout_sec=0.01)
        # 2) Espera a próxima leitura
        self.sensores = None
        while self.sensores is None:
            rclpy.spin_once(self, timeout_sec=0.1)
        return self.sensores