# Ponderada: navegação autônoma em labirinto (ROS 2)

Autor: Leandro Barankiewicz Filho

Solução do desafio de navegação autônoma usando o simulador
[culling_games](https://github.com/rmnicola/culling_games).

- **Parte 1:** com o mapa em mãos, encontrar a rota otimizada até o alvo.
- **Parte 2:** sem o mapa, explorar o labirinto, construir o mapa e
  comprovar que ele é suficiente para reproduzir a rota da Parte 1.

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

Terminal 2 (repetir o `source install/setup.bash` antes):

```bash
ros2 run zico parte1    # Parte 1
ros2 run zico parte2    # Parte 2 (reiniciar o simulador antes)
```

## Estrutura da solução

Todo o meu código está no pacote `zico`, em `src/zico/zico/`:

| Arquivo | Responsabilidade |
|---|---|
| `cliente.py` | Comunicação ROS 2: serviços `/move_command` e `/get_map`, tópico `/culling_games/robot_sensors` |
| `mapa.py` | Montar o mapa, anotar leituras dos sensores, achar fronteiras |
| `planejamento.py` | Rota com A* e conversão da rota em comandos |
| `parte1.py` | Programa principal da Parte 1 |
| `parte2.py` | Programa principal da Parte 2 |

## Parte 1: navegação com mapa

1. **Mapeamento:** o nó pede o mapa completo ao serviço `/get_map`.
2. **Posicionamento:** a posição do robô (`r`) e a do alvo (`t`) são lidas
   do próprio mapa. As coordenadas são `(linha, coluna)`.
3. **Planejamento:** a rota inteira é calculada com A* antes do primeiro passo.
4. **Execução:** os comandos são enviados um por vez pelo serviço
   `/move_command`, e a posição devolvida em cada resposta é comparada com a
   posição prevista no plano.

Resultado no mapa `1.csv`: alvo alcançado em 102 passos.

## Parte 2: mapeamento

O serviço `/get_map` não é usado durante a exploração. O mapa começa vazio.

1. **Posicionamento inicial:** o robô tenta andar contra uma parede. O
   movimento falha e ele não sai do lugar, mas a resposta do `/move_command`
   traz a posição dele e a do alvo.
2. **Exploração por fronteira:** fronteira é uma célula livre conhecida que
   encosta em uma célula desconhecida. O robô repete o ciclo:
   - lê os sensores e anota as 8 células vizinhas no mapa;
   - calcula com o A* a rota até a fronteira mais próxima;
   - vai até lá.

   A exploração termina quando não existe mais fronteira alcançável.
3. **Posicionamento durante o trajeto:** a cada passo o robô calcula a
   própria posição (odometria) e compara com a posição informada pelo
   simulador. Se as duas discordarem, o programa para.
4. **Comprovação:** só depois de terminar a exploração o nó pede o mapa real,
   como gabarito. Ele compara os dois mapas célula a célula e compara a rota
   do A* nos dois mapas.
5. **Demonstração:** o robô volta ao ponto inicial usando o mapa que
   construiu e executa a rota até o alvo.

Resultado no mapa `1.csv`:

- exploração: 677 passos, 339 leituras de sensor, 841 células conhecidas;
- nenhuma célula diferente do mapa real;
- rota de 102 passos, idêntica célula a célula à rota no mapa real.

## Decisões de projeto

- **Linguagem: Python.** Mesma do simulador, código curto.
- **Mapa como dicionário `{(linha, coluna): símbolo}`.** Não exige conhecer o
  tamanho do mapa de antemão. O mesmo formato serve para o mapa completo da
  Parte 1 e para o mapa parcial da Parte 2. Célula ausente do dicionário é
  célula desconhecida, e o planejamento a trata como parede.
- **Algoritmo de rota: A\*.** Garante a menor rota, igual à BFS, examinando
  menos células por usar a posição do alvo como guia (distância de
  Manhattan). A DFS foi descartada por não garantir a menor rota.
- **Posicionamento: odometria conferida com o simulador.** Duas fontes
  independentes que precisam concordar a cada passo.
- **Exploração por fronteira.** Anda menos que a DFS com backtracking e
  reaproveita o A* da Parte 1. Células cujas vizinhas já são todas conhecidas
  não são visitadas, porque não há nada novo para ver.
- **Explorar tudo antes de parar.** Parar ao ver o alvo não garante a rota:
  o robô pode enxergar o alvo pela diagonal, através de uma quina, sem
  conhecer um caminho até ele, e um atalho pode estar na área não explorada.
- **Nunca pisar no alvo durante a exploração.** O simulador encerra o jogo
  quando o robô chega ao alvo. Durante a exploração o alvo é tratado como
  parede.

## Dificuldades encontradas

- **Leitura atrasada dos sensores:** logo após um movimento pode chegar uma
  leitura publicada antes dele. O nó descarta o que chega nos primeiros 30 ms
  e usa a leitura seguinte.
- **QoS do tópico de sensores:** o simulador publica em `BEST_EFFORT`. Um
  subscriber com QoS padrão não recebe nada e não mostra erro.
- **Caminho com espaço e acento:** o build do `cg_interfaces` falha em
  caminhos como `Área de trabalho`.
- **Mover a pasta depois de compilar:** é preciso apagar `build`, `install` e
  `log` e compilar de novo.
- **`Package not found`:** falta do `source install/setup.bash`, que precisa
  ser repetido em todo terminal novo e depois de cada build.