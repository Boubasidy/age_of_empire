class Menu :
    
    def __init__(self):
        self.Nb_player =  0
        self.Start_condition = {} #conditions de depart genre ressources etc il me semble c'est comme ca que tu fais une liste {Food , Wood , Gold}
        self.Map_Size = 0,0 # taille de la map et peut etre implanter style de map ?? genre tous au middle 
        self.Actual_Save = None # c'est la sauvegarde mais cest None by default askip d'apres ethan


    """gestion du nombre de joueur """


    def Get_Nb_Player(self):
        return self.Nb_player
    
    
    def  Set_Nb_Player(self, Nb_player):
        if isinstance (Nb_player , int) and Nb_player > 0 :
            self.Nb_player = Nb_player
        else:
            print("erreur de type ou de valeur met une valeur positif et entiere")



    """gestion des conditions de départ"""

    def Get_Start_condition (self):
        return self.Start_condition
    
    def  Set_Start_condition (self,Start_condition):
        if isinstance (Start_condition ,dict):
            self.Start_condition = Start_condition
        else :
            print("Mauvaise condition de depart")






    """gestion de la generation de map """

    def  Get_Map_Size (self):
        return self.Map_Size
    
    def  Set_Map_Size (self,Map_Size):
       if isinstance  (Map_Size , tuple)  and len(Map_Size) == 2 and isinstance(Map_Size[0] , int) and isinstance (Map_Size[1] , int):
            self.Map_Size =  Map_Size
       else :
            print("Mauvaise taille de map")





    """gestion de la sauvegarde"""


    def  Get_Actual_Save (self):
        return self.Actual_Save
    
    def  Set_Actual_Save (self,file):
       self.Actual_Save = file



    """Gestion du démarrage"""


    def Start_Game(self):
        # Vérifier que les conditions de départ sont un dict non vide et que chaque ressource est un entier > 0
        if self.Start_condition and all(isinstance(value, int) and value > 0 for value in self.Start_condition.values()):
            print("Démarrage du jeu avec les conditions suivantes :")
            print("Nombre de joueurs :", self.Nb_player)
            print("Conditions de départ :", self.Start_condition)
            print("Taille de la carte :", self.Map_Size)
        else:
            print("Erreur : Les conditions de départ ne sont pas valides.")


    def End_Game(self):
        print("Aller la partie est finie vas te doucher")


#
#
#
#   __________      _______             __________
#       |           |                       |
#       |           |                       |
#       |           |__                     |
#       |           |                       |
#       |           |                       |
#       |           |______   s             |
# 
# 


# Créer une instance du menu
#menu = Menu()

# Configurer le menu
#menu.Set_Nb_Player(4)
#menu.Set_Start_condition({'bois': 200, 'nourriture': 150})
#menu.Set_Map_Size((100, 100))

# Afficher les paramètres actuels
#print("Nombre de joueurs:", menu.Get_Nb_Player())
#print("Conditions de départ:", menu.Get_Start_condition())
#print("Taille de la carte:", menu.Get_Map_Size())

# Démarrer le jeu
#menu.Start_Game()

# Finir le jeu
#menu.End_Game()
