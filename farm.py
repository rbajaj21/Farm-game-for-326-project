#Rijool Bajaj Final Project


import re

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
        
    def plant(self, crop_name):
        if crop_name not in CROPS_NAME:
           raise ValueError(f'"{crop_name}" is not a crop in this game :(). Type "shop" to see crops. :D')
        crop = CROPS_NAME[crop_name]()
        if crop.cost > self.money:
            raise ValueError(f"You do not have enough money yet! :( {crop_name} costs ${crop.cost}, you have ${self.money}.")
        self.money -= crop.cost
        self.field.append(crop)
        return crop

    def water_all(self):
        for crop in self.field:
            crop.water()

    def harvest(self):
        still_growing = []
        earned = 0
        for crop in self.field:
            if crop.crop_ready():
                earned += crop.selling_prices
                if crop.name in self.field_harvested:
                    self.field_harvested[crop.name] += 1
                else:
                    self.field_harvested[crop.name] = 1
            else:
                still_growing.append(crop)
        self.field = still_growing
        self.money += earned
        return earned

    def sleep(self):
        for crop in self.field:
            crop.grow()
        self.day += 1
    
expressions = r"^([a-z]+)(\s+([a-z]+))?$"


def show_help():
    print("Commands:")
    print("shop            shows what you can plant")
    print("plant <crop>    plant a crop, for example: plant pumpkin")
    print("water           waters every crop you have")
    print("field           shows your crops")
    print("harvest         pick and sell ready crops")
    print("sleep           go to the next day")
    print("quit            end the game :( ")
    

def show_shop():
    all_crops = [crop_class() for crop_class in CROPS_NAME.values()]
    for crop in sorted(all_crops, key=lambda crop: crop.cost):
        print(f"{crop.name}: costs ${crop.cost}, This crop grows in {crop.growing_days} days, and sells for ${crop.selling_prices}")


def show_field(farmer):
    if len(farmer.field) == 0:
        print("Your field is currently empty. :( ")
    for crop in farmer.field:
        print(f"{crop}")
        
def play(farm_owner, season_length_left):
    print(f"Welcome to your farm, {farm_owner.name}! You have {season_length_left} days.")
    show_help()
    while farm_owner.day <= season_length_left:
        farm_owner_input = input(f"\nDay {farm_owner.day} | ${farm_owner.money} > ").strip().lower()
        match = re.search(expressions, farm_owner_input)
        if match is None:
            print("I didnt understand that. Type 'help' to see commands.")
            continue
        action = match.group(1)
        crop_name = match.group(3)
        try:
            if action == "help":
                show_help()
            elif action == "shop":
                show_shop()
            elif action == "plant":
                if crop_name is None:
                    raise ValueError("what are you trying to plant? Try 'plant wheat'.")
                crop = farm_owner.plant(crop_name)
                print(f"Planted {crop.name}! You have ${farm_owner.money} left.")
            elif action == "water":
                farm_owner.water_all()
                print("You watered all your crops.")
            elif action == "field":
                show_field(farm_owner)
            elif action == "harvest":
                profit_earned = farm_owner.harvest()
                if profit_earned == 0:
                    print("Nothing is ready to harvest yet. :( ")
                else:
                    print(f"Harvested! +${profit_earned}. You have ${farm_owner.money}.")
            elif action == "sleep":
                farm_owner.sleep()
                print(f"Good night, sleep well! :D It's now day {farm_owner.day}.")
            elif action == "quit":
                break
            else:
                raise ValueError(f'"{action}" is not a command. Type "help".')
        except ValueError as error:
            print(f"{error}")
    print(f"Game over! {farm_owner.name} finished with ${farm_owner.money}.")
    print(f"Harvested: {farm_owner.field_harvested}")


if __name__ == "__main__":