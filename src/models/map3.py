from random import *
from math import *
from .classTile import Tile
from .building import *
from .position import Position

#reste à gérer les probas d'apparation et les tuiles walkable/ unwalkable

class Map :
    """
    Gère la carte du jeu, ses éléments (cases, ressources, bâtiments).
    """

    def __init__ (self, width, height):
        self.width = width
        self.height = height
        self.tiles = [' ', 'W', 'G', 'F', 'K', 'A', 'B','S', 'C', 'H', 'T', 'a', 'h', 's', 'v']

        self.grid =[]

    def __repr__(self):
        """Affiche la carte sous forme de grille."""
        return "\n".join(" ".join(f"{'X' if not tile.is_traversable else 'O'}" for tile in row) for row in self.grid)

    def distance (self, loc1, loc2) :
        return sqrt((loc2[0]-loc1[0])**2 + (loc2[1]-loc1[1])**2)

    def get_tile(self, x: int, y: int) -> Tile:
        """Retourne la tuile à la position (x, y) de la carte."""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[x][y]
        return None

    def get_town_centers(self):
        """
        Retourne une liste des instances de Town Centers sur la carte.
        """
        town_centers = []
        for row in self.grid:
            for tile in row:
                if isinstance(tile.building, Town_Center):
                    town_centers.append(tile)
        return town_centers


    def create_empty_map (self) :
        for i in range (self.height):
            self.grid.append([])
        for i in range (self.height):    
            for j in range(self.width):
                self.grid[i].append(Tile(' ', True, Position(i,j), self, []))


    def set_TownHall(self, NB_JOUEURS):
        town_centers = []

        if NB_JOUEURS >= 2:
            x1, y1 = randint(2, self.height - 2), randint(2, self.width // 2)
            x2, y2 = randint(2, self.height - 2), randint(self.width // 2, self.width - 2)
            pos1= Position(x1,y1)         
            pos2= Position(x2,y2)         

            self.grid[x1][y1] = Tile("T1", False, pos1, self, [], Town_Center("Town Center 1",1, pos1)) 
            self.grid[x2][y2] = Tile("T2", False, pos2, self, [], Town_Center ("Town Center 2",2, pos2))
            town_centers.append(pos1)
            town_centers.append(pos2)

        if NB_JOUEURS >= 3:
            x3, y3 = randint(self.height // 2, self.height - 2), randint(self.width // 4, (3 * self.width) // 4)
            pos3 = Position(x3, y3)
            self.grid[x3][y3] = Tile("T3", False, pos3, self, [], Town_Center("Town Center 3",3, pos3))
            town_centers.append(pos3)

        if NB_JOUEURS == 4:
            x4, y4 = randint(2, self.height // 2), randint(self.width // 2, self.width - 2)
            pos4 = Position(x4, y4)
            self.grid[x4][y4] = Tile("T4", False, pos4, self, [], Town_Center("Town Center 4",4, pos4))
            town_centers.append(pos4)

        return town_centers
        
    def random_map (self, Townhalls_loc) :
        #on remplit full aléatoire la map
        gold_mine_count = 10
        for i in range (self.height):    
            for j in range(self.width):
                if (i,j) in Townhalls_loc :
                    continue
                elif (i, j) not in Townhalls_loc :
                    self.grid[i][j] = Tile(choices(['  ','W '],[85, 15]), True,Position(i,j),self, [])
        for k in range(gold_mine_count):
            x, y = randint(0, self.width-1) , randint(0, self.height-1)
            self.grid[x][y] = Tile ('GM', False, Position(x,y), self, [])


    def Gold_in_the_middle (self, Townhalls_loc, Nb_player) :
        """
        Génère une carte avec des plaines, des arbres et accumule toutes les Gold Mines
        dans une zone centrale.
        """
        gold_mine_count = 10
        # Initialiser la grille avec des plaines et des arbres aléatoires
        for y in range(self.height):
            row = []
            for x in range(self.width):
                self.grid[y][x] = Tile(choices(["  ", "W "], [70, 30]), False, Position(y,x) ,self, [])

        # Définir la zone centrale
        center_width = max(3, self.width // 4)  # Taille minimale du carré central
        center_height = max(3, self.height // 4)
        center_x_start = (self.width - center_width) // 2
        center_y_start = (self.height - center_height) // 2

        # Ajouter des Gold Mines dans la zone centrale
        gold_added = 0
        for y in range(center_y_start, center_y_start + center_height):
            for x in range(center_x_start, center_x_start + center_width):
                if gold_added < gold_mine_count:
                    self.grid[y][x] = Tile('GM', False, Position(y,x) ,self, [])
                    gold_added += 1

        print(f"Génération terminée : {gold_added} Gold Mines placées au centre.")



    def generate_map(self, nb_player, game_mode):
        #on créer une map vide :
        self.create_empty_map()
        #on place les townhall :
        Townhalls_loc = self.set_TownHall(nb_player) 
        if game_mode == 1 :
            self.random_map(Townhalls_loc)
        if game_mode == 2 :
            self.Gold_in_the_middle(Townhalls_loc, nb_player)
    
    def print_map(self):
        for i in range(self.height):
            print("")  # Saut de ligne pour chaque rangée
            for j in range(self.width):
                tile = self.grid[i][j]
                
                if tile.have_units():  # Si la tuile contient des unités
                    print(f"{tile.terrain_type[0]}[{tile.wich_units()}] ", end="")  # Affiche le type de terrain et les unités
                else:
                    print(f"{tile.terrain_type[0]}     ", end="")  # Affiche uniquement le type de terrain
        print("\n")

map = Map(10,10)
map.generate_map(3, 1)
map.print_map()