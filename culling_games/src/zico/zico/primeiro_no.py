import rclpy
from rclpy.node import Node
from cg_interfaces.srv import MoveCmd


class PrimeiroNo(Node):
    def __init__(self):
        super().__init__('primeiro_no')
        # Cliente: o lado que faz pedidos ao serviço /move_command
        self.cliente_mover = self.create_client(MoveCmd, '/move_command')
        while not self.cliente_mover.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Esperando o simulador...')

    def mover(self, direcao):
        pedido = MoveCmd.Request()
        pedido.direction = direcao
        futuro = self.cliente_mover.call_async(pedido)   # envia o pedido
        rclpy.spin_until_future_complete(self, futuro)   # espera a resposta
        return futuro.result()


def main():
    rclpy.init()
    no = PrimeiroNo()
    for direcao in ['up', 'right', 'down', 'left']:
        r = no.mover(direcao)
        print(direcao, r.success, r.robot_pos.tolist(), r.target_pos.tolist())
    no.destroy_node()
    rclpy.shutdown()