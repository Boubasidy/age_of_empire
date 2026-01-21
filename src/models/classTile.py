from random import *
from math import *
from .position import Position

class Tile :
    """
    représente une case de la carte (plaine, montagne, eau, etc...)
    """
    def __init__(self, terrain_type, is_walkable, position: Position, mother_map, units=[], building=None,belongs_to_building=None):# ajoutter unité et nb unité ?
        self.terrain_type = terrain_type #terrain_type : W, GM, SM or batiments
        self.is_walkable = True #(T/F)
        self.position = position #(Position(x,y)
        self.units = units #liste des unités présentes sur la case
        self.mother_map = mother_map
        self.building = building
        self.belongs_to_building = belongs_to_building # Reference au batiment maitre

    
    def __repr__ (self):
        if self.have_units():
            return self.print_unit()
        return self.terrain_type


    def add_unit(self, unit):
        """
        Ajoute une unité du type correspondant au dictionnaire des unités.
        Le type de l'unité doit être une clé du dictionnaire.
        """
        self.units.append(unit)
        
    
    def remove_unit(self, unit_type):
        """
        Retire une unité du type correspondant dans le dictionnaire.
        Ne fait rien si l'unité n'est pas présente.
        """
        for i in range (len(self.units)):
            if unit_type in self.units :
                del self.units[i]
                return
        print(f"Impossible de retirer une unité '{unit_type}', aucune n'est présente.")
        

    def wich_units(self):
        """Retourne une représentation des unités présentes."""
        if not self.have_units():
            return ""
        unit_counts = {}
        for unit in self.units:
            unit_type = unit.type
            unit_counts[unit_type] = unit_counts.get(unit_type, 0) + 1
        return ", ".join(f"{unit} x{count}" for unit, count in unit_counts.items())


    def have_units(self):
        """
        Vérifie s'il y a au moins une unité présente sur la tuile.
        """
        for i in range(len(self.units)) :
            if self.units[i] != 0 :
                return True
        return False
    
    def get_nb_units(self):
        """
        Retourne une chaîne de caractères listant les types d'unités présentes sur cette tuile.
        """
        n =0
        if self.have_units :
            for unit in  self.units :
                n  += self.units[unit]
            return n
        else :
            return n
    
    def print_unit(self):
        for unit_key in self.units :
            if self.units[unit_key]  != 0 :
                return f'{unit_key}{self.units[unit_key]}'


    def is_traversable(self):
        """
        Vérifie si la tuile est praticable.
        """
        # Vérifie si la tuile est marchable (eau, montagne ne le sont pas par exemple)
        if not self.is_walkable:
            return False

        # Si le terrain est vide ou contient des unités 's', 'h', 'a', 'v', elle est praticable
        return True

    
    def distance (self, loc1, loc2) :
        return sqrt((loc2[0]-loc1[0])**2 + (loc2[1]-loc1[1])**2)

    def is_near_edge(self, mother_map ):
        if self.position.x == 0 or self.position.y == mother_map.width or self.position.x == mother_map.height or self.position.y== 0 :
            return True
        else :
            return False

    def neightboors_of(self, position, lenght, mother_map):
        neightboors_list = []
        for i in range(max(0, position.x  - lenght), min(self.mother_map.heigh, position.x  + lenght + 1)):
            for j in range(max(0, position.y - lenght), min(self.mother_map.width, position.y + lenght + 1)):
                if (i, j) != position and sqrt((i - position.x ) ** 2 + (j - position.y) ** 2) <= lenght:
                    neightboors_list.append((i, j))
        return neightboors_list

    def mark_building_tiles(building):
        """
        Marque les tuiles autour d'un bâtiment comme appartenant à ce bâtiment.
        Cela permet d'éviter des constructions trop proches et de laisser de l'espace pour les unités.
        """
        x, y = building.position.x, building.position.y
        size = building.size  # Taille du bâtiment (par ex : (3, 3))

        # Parcours de toutes les tuiles occupées par le bâtiment et leurs voisins directs
        for dx in range(-1, size[0] + 1):
            for dy in range(-1, size[1] + 1):
                tile_x, tile_y = x + dx, y + dy
                if 0 <= tile_x < self.mother_map.width and 0 <= tile_y < self.mother_map.heigh:
                    tile = self.mother_map.grid[tile_x][tile_y]
                    tile.belongs_to_buildings = True

            
    def random_neightboors(self, neightboors_list, n, mother_map) : #lenght = rayon pour considérer comme voisin, N = nb de voisins à tirer
        
        random_neightboors =[]
        for i in range(0, n):
            #print("n ==", neightboors_list[i])
            random_neightboors.append(neightboors_list[i])
        
        return random_neightboors


class Food(Tile):
    """
    Représente une tuile de forêt (Food).
    """
    def __init__(self, position, mother_map,quantity=150, units=None):
        if units is None:
            units = []  # Initialisation des unités à 0 par défaut
        super().__init__(terrain_type='F', is_walkable=True, position=position, mother_map=mother_map, units=units)
        self.quantity = quantity

    def is_passable(self):
        # Les champs sont traversables par défaut
        return True



class Wood(Tile):
    """
    Représente une tuile de forêt (Wood).
    """
    def __init__(self, position, mother_map,quantity=150, units=None):
        if units is None:
            units = []  # Initialisation des unités à 0 par défaut
        super().__init__(terrain_type='W', is_walkable=False, position=position, mother_map=mother_map, units=units)
        self.quantity = quantity

    def is_passable(self):
        # Les forêts ne sont pas traversables par défaut
        return False


class GoldMine(Tile):
    """
    Représente une tuile de mine d'or (Gold Mine).
    """
    def __init__(self, position, mother_map, quantity=150, units=None):
        if units is None:
            units = []  # Initialisation des unités à 0 par défaut
        super().__init__(terrain_type='GM', is_walkable=False, position=position, mother_map=mother_map, units=units)
        self.quantity = quantity
        
    def is_passable(self):
        # Les mines d'or ne sont pas traversables par défaut
        return False


class Plain(Tile):
    """
    Représente une tuile de plaine (Plain).
    """
    def __init__(self, position, mother_map, units=None, building=None):
        if units is None:
            units = []  # Initialisation des unités à 0 par défaut
        super().__init__(terrain_type=' ', is_walkable=True, position=position, mother_map=mother_map, units=units, building=building)

    def is_passable(self):
        # Les plaines sont toujours traversables
        return True
    
class TownHall(Tile):
    """
    Représente une tuile TownHall, associée à un joueur.
    """
    def __init__(self, player_number, position, mother_map, units=None):
        # Le nom de la tuile sera "T" suivi du numéro du joueur (ex: T1, T2)
        self.player_number = player_number  # Numéro du joueur
        if units is None:
            units = []  # Initialisation des unités à 0 par défaut
        super().__init__(terrain_type=f"T{player_number} ", is_walkable=False, position=position, mother_map=mother_map, units=units)


    def __str__(self):
        # On retourne l'affichage "T1" pour le joueur 1, "T2" pour le joueur 2, etc.
        return f"T{self.player_number}"
