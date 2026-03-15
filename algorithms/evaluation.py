from __future__ import annotations

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from world.game_state import GameState


def evaluation_function(state: GameState) -> float:
    """
    Evaluation function for non-terminal states of the drone vs. hunters game.

    A good evaluation function can consider multiple factors, such as:
      (a) BFS distance from drone to nearest delivery point (closer is better).
          Uses actual path distance so walls and terrain are respected.
      (b) BFS distance from each hunter to the drone, traversing only normal
          terrain ('.' / ' ').  Hunters blocked by mountains, fog, or storms
          are treated as unreachable (distance = inf) and pose no threat.
      (c) BFS distance to a "safe" position (i.e., a position that is not in the path of any hunter).
      (d) Number of pending deliveries (fewer is better).
      (e) Current score (higher is better).
      (f) Delivery urgency: reward the drone for being close to a delivery it can
          reach strictly before any hunter, so it commits to nearby pickups
          rather than oscillating in place out of excessive hunter fear.
      (g) Adding a revisit penalty can help prevent the drone from getting stuck in cycles.

    Returns a value in [-1000, +1000].

    Tips:
    - Use state.get_drone_position() to get the drone's current (x, y) position.
    - Use state.get_hunter_positions() to get the list of hunter (x, y) positions.
    - Use state.get_pending_deliveries() to get the set of pending delivery (x, y) positions.
    - Use state.get_score() to get the current game score.
    - Use state.get_layout() to get the current layout.
    - Use state.is_win() and state.is_lose() to check terminal states.
    - Use bfs_distance(layout, start, goal, hunter_restricted) from algorithms.utils
      for cached BFS distances. hunter_restricted=True for hunter-only terrain.
    - Use dijkstra(layout, start, goal) from algorithms.utils for cached
      terrain-weighted shortest paths, returning (cost, path).
    - Consider edge cases: no pending deliveries, no hunters nearby.
    - A good evaluation function balances delivery progress with hunter avoidance.
    """
    # TODO: Implement your code here
  
    if state.is_win():
        return 999999.0
    if state.is_lose():
        return -999999.0

    drone_pos = state.get_drone_position()
    score = state.get_score()
    deliveries = state.get_pending_deliveries()
  #Cálculo de la distancia Manhattan a la entrega más cercana para incentivar el progreso hacia las entregas, con un bonus que disminuye a medida que la distancia aumenta.
    min_delivery_dist = float('inf')
    for delivery_pos in deliveries:
        dist = abs(drone_pos[0] - delivery_pos[0]) + abs(drone_pos[1] - delivery_pos[1])
        if dist < min_delivery_dist:
            min_delivery_dist = dist
    
    delivery_bonus = 0.0
    if min_delivery_dist > 0 and min_delivery_dist != float('inf'):
        delivery_bonus = 10.0 / min_delivery_dist

    hunter_penalty = 0.0
    num_agents = state.get_num_agents()
    for i in range(1, num_agents):
        hunter_pos = state.get_hunter_position(i)
        dist = abs(drone_pos[0] - hunter_pos[0]) + abs(drone_pos[1] - hunter_pos[1])
        if dist <= 2:
            hunter_penalty -= 500.0
        elif dist <= 4:
            hunter_penalty -= (20.0 / dist)
   
    return score + delivery_bonus + hunter_penalty
    # La heurística evalúa la mayoría de estados posibles sumando el puntaje base del juego, un puntaje asignado de forma inversamente proporcional a la distancia Manhattan de la entrega más cercana y una penalización fuertemente negativa si hay cazadores a una distancia corta (para garantizar la supervivencia).
    # Esta evaluación afecta el desempeño de Minimax y Alpha-Beta Pruning de manera drástica: al ofrecer un cálculo teniendo en cuenta estados durante el juego, en lugar de solo evaluar al final del juego, 
    # permite que las comparaciones entre valores en los nodos padre sean precisas en profundidades limitadas. En Alpha-Beta Pruning, esta diferenciación rápida de estados extremadamente malos (cazadores cerca) o buenos (entregas cerca) permite actualizar fuertemente los límites de alpha y beta desde las primeras ramas exploradas, 
    # desencadenando podas masivas en el resto del árbol de decisiones y reduciendo radicalmente el tiempo de ejecución del programa. 
    
  