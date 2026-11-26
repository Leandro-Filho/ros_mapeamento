# Ponderada: navegação autônoma em labirinto (ROS 2)

Autor: Leandro Barankiewicz Filho

Solução do desafio de navegação autônoma usando o simulador
[culling_games](https://github.com/rmnicola/culling_games).

- **Parte 1:** com o mapa em mãos, encontrar a rota otimizada até o alvo.
- **Parte 2:** sem o mapa, explorar o labirinto, construir o mapa e
  comprovar que ele é suficiente para reproduzir a rota da Parte 1.

## Ambiente

- ROS 2 Jazzy
- Python 3.12
- Desenvolvido em Ubuntu 25.10 com ROS 2 instalado via RoboStack
  (ambiente conda `ros_env`)

## Como executar

    git clone <link-do-meu-repositorio>
    cd <pasta-do-projeto>
    colcon build
    source install/setup.bash
    ros2 run cg maze -- --map 1.csv

## Parte 1: navegação com mapa

(a preencher)

## Parte 2: mapeamento

(a preencher)

## Decisões de projeto

(a preencher)

## Dificuldades encontradas

- O build falha se o projeto estiver em um caminho com espaço ou acento
  (ex.: `Área de trabalho`). A solução foi manter o projeto em um caminho
  simples.