
from math import sqrt
from .map3 import *
def find_nearest_storage(villager,player):
    "retourne le building de stockage le plus proche du villageois"
    storage = None
    villager_pos_x = villager.get_x()
    villager_pos_y = villager.get_y()
    player_builds = player.get_buildings()
    for build in player_builds:
        if build.is_dropable():
            if not storage:
                storage = build
            else:
                if sqrt((villager_pos_x + build.get_pos_x())**2+(villager_pos_y + build.get_pos_y())**2) < sqrt((villager_pos_x + storage.get_pos_x())**2+(villager_pos_y + storage.get_pos_y())**2):
                    storage = build
    return storage


#Todo
def is_possible_to_build_here(building , map : Map):
    """Vérifie si le bâtiment peut être construit à cet endroit."""

    return True
