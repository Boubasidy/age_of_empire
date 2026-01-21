from random import randint, sample, choices
from math import sqrt

# Classes de base pour les unités
class Unit:
    pass

class swordman(Unit):
    pass

class horseman(Unit):
    pass

class villager(Unit):
    pass

class archer(Unit):
    pass

# Classe Building
class Building:
    def __init__(self, name, cost: list, construction_time: int, HP: int, size: tuple, localisation: tuple, player_id: int):
        self.name = name
        self.cost = cost 
        self.construction_time = construction_time
        self.HP = HP 
        self.size = size
        self.localisation = localisation
        self.player_id = player_id  # Ajout de player_id

class TownHall(Building):
    def __init__(self, player_id, localisation, mother_map):
        super().__init__("Town Hall", [0, 350, 0], 150, 1000, (4, 4), localisation, player_id)
        self.mother_map = mother_map
        self.localisation = localisation

class Barrack(Building):
    def __init__(self, player_id, localisation):
        super().__init__("Barrack", [0, 175, 0], 50, 500, (3, 3), localisation, player_id)

class Stable(Building): 
    def __init__(self, player_id, localisation):
        super().__init__("Stable", [0, 175, 0], 50, 500, (3, 3), localisation, player_id)

class ArcheryRange(Building):
    def __init__(self, player_id, localisation):
        super().__init__("Archery Range", [0, 175, 0], 50, 500, (3, 3), localisation, player_id)

# Classes de tuile
class Tile:
    def __init__(self, terrain_type, is_walkable, location, mother_map, units=None):
        self.terrain_type = terrain_type
        self.is_walkable = is_walkable
        self.location = location
        self.units = units if units else {'s': 0, 'h': 0, 'a': 0, 'v': 0}
        self.mother_map = mother_map

    def __repr__(self):
        return self.terrain_type

# Autres classes de terrain
class Wood(Tile):
    def __init__(self, location, mother_map , units=None):
        super().__init__(terrain_type='W', is_walkable=False, location=location, mother_map=mother_map, units=units)

class GoldMine(Tile):
    def __init__(self, location, mother_map , units=None):
        super().__init__(terrain_type='GM', is_walkable=False, location=location, mother_map=mother_map, units=units)

class Plain(Tile):
    def __init__(self, location, mother_map , units=None):
        super().__init__(terrain_type='  ', is_walkable=True, location=location, mother_map=mother_map , units=units)

# Classe de carte
class Map:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = [[Plain((i, j), self) for j in range(width)] for i in range(height)]

    def create_empty_map(self):
        self.grid = [[Plain((i, j), self) for j in range(self.width)] for i in range(self.height)]

    def set_town_halls(self, num_players):
        locations = []
        if num_players == 2:
            locations.extend([
                (randint(2, self.height - 2), randint(2, self.width // 2)),
                (randint(2, self.height - 2), randint(self.width // 2, self.width - 2))
            ])
        for idx, loc in enumerate(locations):
            self.grid[loc[0]][loc[1]] = TownHall(idx + 1, loc, self)
        return locations

    def generate_random_map(self, townhall_locs, num_players):
        for i in range(self.height):
            for j in range(self.width):
                if (i, j) in townhall_locs:
                    self.grid[i][j]= Tile('T', False, (i,j), self)
                
                tile_choice = choices(['  ', 'W', 'GM'], [80, 5, 2])[0]
                if tile_choice == 'W':
                    self.grid[i][j] = Wood((i, j), self)
                elif tile_choice == 'GM':
                    self.grid[i][j] = GoldMine((i, j), self)

    def generate_map(self, nb_player):
        self.create_empty_map()
        townhall_locs = self.set_town_halls(nb_player)
        self.generate_random_map(townhall_locs, nb_player)

    def print_map(self):
        map_display = [["." for _ in range(self.width)] for _ in range(self.height)]

        for i in range(self.height):
            for j in range(self.width):
                tile = self.grid[i][j]

                if isinstance(tile, TownHall):
                    map_display[i][j] = 'T' if tile.player_id == 1 else 't'  # 'T' pour joueur 1, 't' pour joueur 2
                elif isinstance(tile, Barrack):
                    map_display[i][j] = 'B' if tile.player_id == 1 else 'b'  # 'B' pour joueur 1, 'b' pour joueur 2
                elif isinstance(tile, Stable):
                    map_display[i][j] = 'S' if tile.player_id == 1 else 's'  # 'S' pour joueur 1, 's' pour joueur 2
                elif isinstance(tile, ArcheryRange):
                    map_display[i][j] = 'A' if tile.player_id == 1 else 'a'  # 'A' pour joueur 1, 'a' pour joueur 2
                elif isinstance(tile, Wood):
                    map_display[i][j] = 'W'  # 'W' pour Wood
                elif isinstance(tile, GoldMine):
                    map_display[i][j] = 'G'  # 'G' pour GoldMine
                elif isinstance(tile, Plain):
                    map_display[i][j] = ' '  # Espace pour les plaines

        for row in map_display:
            print(" ".join(row))


# Exemple d'utilisation :
map_instance = Map(15, 15)
map_instance.generate_map(2)
map_instance.print_map()
