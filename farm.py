#Rijool Bajaj Final Project

class crops:
    def __init__(self, name, cost, growing_days, selling_prices):
        self.name = name
        self.cost = cost
        self.growing_days = growing_days
        self.selling_prices = selling_prices
        self.days_plants_grew = 0
        self.water_plants = False
        
    def water(self):
        self.water_plants = True
    def grow(self):
        if self.water_plants:
            self.days_plants_grew += 1 
        self.water_plants = False
    def crop_ready(self):
        return self.days_plants_grew >= self.growing_days
    def __str__(self):
        if self.crop_ready():
            return f"{self.name} (ready to be harvested! :DDD)"
        return f"{self.name} ({self.days_plants_grew}/{self.growing_days} days)"

class Wheat(crops):
    def __init__(self) -> None:
        super().__init__("wheat", 4, 2, 14)
class Potato(crops):
    def __init__(self) -> None:
        super().__init__("potato", 7, 3, 22)
class Pumpkin(crops):
    def __init__(self) -> None:
        super().__init__("pumpkin", 15, 5, 50)
class Corn(crops):
    def __init__(self) -> None:
        super().__init__("corn", 20, 7, 70)
CROPS_NAME = {"wheat": Wheat, "potato": Potato, "pumpkin": Pumpkin, "corn": Corn,}


class player:
    def __init__(self, name, money=30):
        self.name = name
        self.money = money
        self.day = 1
        self.field =[]
        self.field_harvested = {}
        
    def plant