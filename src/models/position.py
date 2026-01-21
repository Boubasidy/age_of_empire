from math import sqrt

class Position:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        return "("+ str(self.x) + "," + str(self.y) +")"
    
    def dist(self,enemy_pos):
        return int(round(sqrt((enemy_pos.x - self.x)**2 + (enemy_pos.y-self.y)**2)))