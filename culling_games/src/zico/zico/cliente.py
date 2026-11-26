import rclpy
from rclpy.node import Node
from cg_interfaces.srv import GetMap, MoveCmd


class ClienteSimulador(Node):
    def __init__(self):
        super().__init__('zico')
        self.cliente_mover = self.create_client(MoveCmd, '/move_command')
        self.cliente_mapa = self.create_client(GetMap, '/get_map')
        for cliente in (self.cliente_mover, self.cliente_mapa):
            while not cliente.wait_for_service(timeout_sec=1.0):
                self.get_logger().info('Esperando o simulador...')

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