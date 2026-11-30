# entities/agents/a_star_agent.py
import heapq
from entities.entity import Entity

class AStarAgent(Entity):
    def heuristic(self, pos, goal):
        #Función heurística h(n): Distancia Manhattan.
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

    def calculate_path(self, goal_pos, grid_parser): 
        s = (self.x, self.y)
        meta = goal_pos
        
        # 1 inicializar frontera con s y f(s) = h(s) 
        frontera = []
        heapq.heappush(frontera, (self.heuristic(s, meta), 0, s))
        
        # 2 g(s) = 0, padre(s) = NULO  
        g = {s: 0}
        padre = {s: None}
        
        tie_breaker = 1 
        
        # 3 while la frontera no esté vacía do 
        while frontera:
            # 4 extraer n con menor f(n) 
            _, _, n = heapq.heappop(frontera)
            
            # 5 if n = meta then 
            if n == meta:
                # 6 reconstruir y retornar ruta 
                ruta = []
                actual = n
                while actual is not None:
                    ruta.append(actual)
                    actual = padre[actual]
                ruta.reverse() # Invertir para que vaya desde 's' hasta 'meta'
                return ruta
            
            # 8 foreach vecino v de n do 
            vecinos = self.get_valid_neighbors(n[0], n[1], grid_parser)
            for v in vecinos:
                # 9 gnuevo = g(n) + costo(n, v) 
                # El costo entre celdas adyacentes es unitario (1)
                gnuevo = g[n] + 1
                
                # 10 if v no explorado o gnuevo < g(v) then 
                if v not in g or gnuevo < g[v]:
                    # 11 g(v) = gnuevo, f(v) = g(v) + h(v) 
                    g[v] = gnuevo
                    f_v = gnuevo + self.heuristic(v, meta)
                    
                    # 12 padre(v) = n, insertar v en frontera 
                    padre[v] = n
                    heapq.heappush(frontera, (f_v, tie_breaker, v))
                    tie_breaker += 1
                    
        # 16 return "no hay ruta" 
        return []

    def take_turn(self, player_pos, grid_parser):

        ruta = self.calculate_path(player_pos, grid_parser)
        
        if len(ruta) > 1:
            siguiente_paso = ruta[1]
            self.x, self.y = siguiente_paso[0], siguiente_paso[1]