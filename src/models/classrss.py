class rss : #ressources providers
    
    def __init__(self, name, quantity, localization):
        self.name=name
        self.quantity=quantity
        self.localization=localization
    
class food_mine(rss):
    def __init__(self, name="food_mine", quantity=150, localization=()):
        super().__init__(name, quantity, localization)
        
class tree(rss):
    def __init__(self, name="Tree", quantity=150, localization=()):
        super().__init__(name, quantity, localization)
 
class gold_mine(rss):
    def __init__(self, name="gold_mine", quantity=150, localization=()):
        super().__init__(name, quantity, localization) 


t1=(tree())
print(t1)
