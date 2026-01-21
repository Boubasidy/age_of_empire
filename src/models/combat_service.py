from .unit import Unit 
from .classTile import Tile
from .map2_5DFusion import Map

class Combat_Service:
    """
    Gère les mécaniques de combat entre les unités.
    """
    def __init__(self, game_clock):
        self.game_clock = game_clock  # Chronomètre global

    def is_alive(self,allied):
        """
        Vérifie si une unité est encore en vie.
        """
        return allied.hp>0

    def is_hurt(self,allied,ennemy):
        """
        Applique les dégâts de l'attaquant sur la cible.
        """
        allied.hp = allied.hp-ennemy.damage
         
    def is_in_range(self,allied,ennemy):
        """
        Vérifie si l'ennemi est dans la portée d'attaque de l'allié.
        """
        distance = allied.position.dist(ennemy.position)
        return distance <= allied.range
           
    def attack(self, allied, ennemy):
        """
        Gère une attaque d'une unité sur une autre.
        Si l'ennemi est hors de portée, l'unité se déplace vers lui.
        """
        current_time = self.game_clock.get_time()

        if current_time >= allied.next_attack_time:
            if self.is_in_range(allied, ennemy):
                # Effectuer une attaque si la cible est dans la portée
                self.is_hurt(ennemy, allied)
                print(f"{allied.type} ({allied.position}), attaque {ennemy.type} ({ennemy.position})! {ennemy.type} ({ennemy.position}) a maintenant {ennemy.hp} HP.")
            else:
                 # Calculer une position à portée et définir comme destination
                dx = ennemy.position.x - allied.position.x
                dy = ennemy.position.y - allied.position.y
                distance = (dx**2 + dy**2)**0.5
                if distance > 0:
                    step_x = dx / distance * (distance - allied.range)
                    step_y = dy / distance * (distance - allied.range)
                    allied.destination = allied.position.x + step_x, allied.position.y + step_y

                allied.move_step()  # Déplacer l'unité

            # Met à jour le temps de la prochaine attaque
            allied.next_attack_time = current_time + 1
        else:
            print(f"{allied.type} ({allied.position}) attend avant de pouvoir attaquer (vitesse d'attaque : 1s).")

        
    def fight (self,unit1,unit2):
        """
        Gère un combat entre deux unités.
        Le combat continue jusqu'à ce que l'une des unités meure.
        """
        print("Début du combat...")
        while self.is_alive(unit1) and self.is_alive(unit2):
            self.attack(unit1, unit2)
            if self.is_alive(unit2):  # Vérifie si le défenseur peut riposter
                self.attack(unit2, unit1)

        # Affiche le résultat final
        if self.is_alive(unit1):
            print(f"{unit1.type} a gagné avec {unit1.hp} HP restants.")
        elif self.is_alive(unit2):
            print(f"{unit2.type} a gagné avec {unit2.hp} HP restants.")
        else:
            print("Les deux unités sont mortes.")