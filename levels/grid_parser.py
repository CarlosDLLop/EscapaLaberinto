# levels/grid_parser.py


class LevelParser:
    def __init__(self, level_string):
        self.grid = []
        self.width = 10
        self.height = 10
        self.player_pos = None
        self.agent_pos = None
        self.exit_pos = None
        self.parse_grid(level_string)

    def parse_grid(self, level_string):
        """
        Lee una cadena multilínea de 10x10, almacena la matriz y
        encuentra las coordenadas (x, y) de las entidades.
        """
        self.grid = []
        lines = [line.strip() for line in level_string.strip().split("\n") if line.strip()]

        if len(lines) != 10:
            raise ValueError(
                f"El laberinto debe tener exactamente 10 filas. Se encontraron {len(lines)}."
            )

        for y, row in enumerate(lines):
            if len(row) != 10:
                raise ValueError(f"La fila {y} debe tener exactamente 10 columnas.")

            grid_row = []
            for x, char in enumerate(row):
                grid_row.append(char)
                # Extraer coordenadas mapeadas a pantalla (0,0 en top-left)
                if char == "P":
                    self.player_pos = (x, y)
                elif char == "G":
                    self.agent_pos = (x, y)
                elif char == "E":
                    self.exit_pos = (x, y)

            self.grid.append(grid_row)

    def is_obstacle(self, x, y):
        """Devuelve True si la celda (x, y) contiene un obstáculo (#)."""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x] == "#"
        return True  # Fuera de límites se considera obstáculo

    def is_walkable(self, x, y):
        """Devuelve True si la celda está dentro del tablero y no es muro."""
        return not self.is_obstacle(x, y)

    def get_orthogonal_walkable(self, x, y):
        """Retorna las celdas ortogonalmente adyacentes transitables (útil para UI/sensores)."""
        cells = []
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            nx, ny = x + dx, y + dy
            if self.is_walkable(nx, ny):
                cells.append((nx, ny))
        return cells

    @staticmethod
    def manhattan_distance(pos_a, pos_b):
        """Calcula la distancia Manhattan entre dos posiciones (x, y)."""
        return abs(pos_a[0] - pos_b[0]) + abs(pos_a[1] - pos_b[1])