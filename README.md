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

Pré-requisito: ROS 2 Jazzy. Na raiz do projeto:

```bash
colcon build
source install/setup.bash
```

Terminal 1, o simulador:

```bash
ros2 run cg maze -- --map 1.csv
```

Terminal 2, a solução (repetir o `source install/setup.bash` antes):

```bash
ros2 run zico parte1
```

## Estrutura da solução

Todo o meu código está no pacote `zico`, em `src/zico/zico/`:

| Arquivo | Responsabilidade |
|---|---|
| `cliente.py` | Comunicação ROS 2 com o simulador (serviços `/move_command` e `/get_map`) |
| `mapa.py` | Montar o mapa na memória e desenhá-lo no terminal |
| `planejamento.py` | Encontrar a rota com o algoritmo A* |
| `parte1.py` | Programa principal da Parte 1 |

## Parte 1: navegação com mapa

1. **Mapeamento:** o nó pede o mapa completo ao serviço `/get_map`, que devolve
   uma lista achatada de 841 células e o formato 29x29.
2. **Posicionamento:** a posição inicial do robô (`r`) e a do alvo (`t`) são
   lidas do próprio mapa. As coordenadas são `(linha, coluna)`, com a linha
   crescendo para baixo.
3. **Planejamento:** a rota inteira é calculada com A* antes de o robô dar o
   primeiro passo.
4. **Execução:** (em desenvolvimento)

No mapa `1.csv`, a rota encontrada a partir da posição inicial tem 102 passos.

## Decisões de projeto

- **Linguagem: Python.** É a mesma do simulador e deixa o código curto. A
  velocidade não é problema em um grid de 29x29.
- **Mapa como dicionário `{(linha, coluna): símbolo}`.** Não exige conhecer o
  tamanho do mapa de antemão, então a mesma estrutura serve para o mapa
  completo da Parte 1 e para o mapa parcial que o robô constrói na Parte 2.
  Uma célula que não está no dicionário é tratada como parede.
- **Código separado por responsabilidade.** A comunicação ROS fica isolada da
  lógica, e a Parte 2 reaproveita o cliente, o mapa e o planejamento.
- **Algoritmo de rota: A\*.** Garante a menor rota, igual à BFS, mas examina
  menos células durante a busca porque usa a posição do alvo como guia
  (distância de Manhattan). O ganho é maior em mapas abertos. A DFS foi
  descartada porque devolve o primeiro caminho que encontra, sem garantia de
  ser o menor.

## Dificuldades encontradas

- **Caminho com espaço e acento:** o build do `cg_interfaces` falha se o
  projeto estiver em um caminho como `Área de trabalho`. Solução: manter o
  projeto em um caminho simples.
- **Mover a pasta depois de compilar:** as pastas `build`, `install` e `log`
  guardam o caminho absoluto. Depois de mover o projeto é preciso apagá-las e
  rodar `colcon build` de novo.
- **`Package not found`:** acontece quando falta o `source install/setup.bash`
  no terminal. Ele precisa ser repetido em todo terminal novo e depois de
  cada build.