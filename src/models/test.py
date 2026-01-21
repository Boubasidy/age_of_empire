from classTile import *
from map3 import *
from iaplayer import *
from unit import *
import random

print("\n\n=======================================")
print("Nouveau Test 2:\n\n")
print("=======================================\n\n")

# Fonction pour afficher l'état actuel de la carte (affichage simplifié)
def afficher_carte(m):
    for i in range(m.height):
        ligne = ""
        for j in range(m.width):
            tile = m.grid[i][j]
            # Affiche le type de terrain ou une unité s'il y en a
            unit_str = tile.print_unit() if tile.have_units() else ""
            ligne += f"{tile.terrain_type} {unit_str}".ljust(12)
        print(ligne)
# Test du déplacement

# Initialiser la carte
map_width = 10
map_height = 10
map_jeu = Map(map_width, map_height)
map_jeu.generate_map(2)  # Créer 2 obstacles

# Ajouter un joueur IA et une unité
Destructor = IAPlayer("Destructor")
villager = Villager(Position(1,1), map_jeu)
map_jeu.grid[1][1].units.append(villager)


Destructor.add_unit(villager)

# Afficher la carte avant le déplacement
print("Carte avant le déplacement:")
map_jeu.print_map()
# Déplacer l'unité
Destructor.move_unit_to(villager, 9, 9)

# Afficher la carte après le déplacement
print("\nCarte après le déplacement:")
map_jeu.print_map()
