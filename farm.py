#Rijool Bajaj Final Project
from argparse import ArgumentParser
import sqlite3
import sys
import pandas as pd
import re
import requests
from bs4 import BeautifulSoup
#not sure if I needed doc strings as it didn't say but I added it in case :D
class crops:
    """ This is how the crop can plant water grow and sell over time
    name is a string for the users name, the cost is the int and shows the money needed to plant each crop
    growing days is how long it takes the plant to grow.
    selling prices shows how much the crop sells for.
    days plants grew shows how long the plants been growing.
    water plants checks if it was watered or not."""
    def __init__(self, name, cost, growing_days, selling_prices):
        self.name = name
        self.cost = cost
        self.growing_days = growing_days
        self.selling_prices = selling_prices
        self.days_plants_grew = 0
        self.water_plants = False
        
    def water(self):
        """This waters the crop"""
        self.water_plants = True
    def grow(self):
        """This grows the crops"""
        if self.water_plants:
            self.days_plants_grew += 1 
        self.water_plants = False
    def crop_ready(self):
        """this checks if the crops is ready or not to be harvested"""
        return self.days_plants_grew >= self.growing_days
    def __str__(self):
        """This shows the crops progress over time :D"""
        if self.crop_ready():
            return f"{self.name} (ready to be harvested! :DDD)"
        return f"{self.name} ({self.days_plants_grew}/{self.growing_days} days)"

class Wheat(crops):
    """This is wheat which costs 4 dollars to buy, takes 2 days to grow and sells for 14"""
    def __init__(self) -> None:
        super().__init__("wheat", 4, 2, 14)
class Potato(crops):
    """This is Potato which costs 7 dollars to buy, takes 3 days to grow and sells for 22"""
    def __init__(self) -> None:
        super().__init__("potato", 7, 3, 22)
class Pumpkin(crops):
    """This is pumpkin which costs 15 to buy takes 5 days and sells for 50"""
    def __init__(self) -> None:
        super().__init__("pumpkin", 15, 5, 50)
class Corn(crops):
    """This is corn which costs 20 dollars, takes 7 days to grow and sells for 70"""
    def __init__(self) -> None:
        super().__init__("corn", 20, 7, 70)
CROPS_NAME = {"wheat": Wheat, "potato": Potato, "pumpkin": Pumpkin, "corn": Corn,}
#Used a API from https://open-meteo.com very cool website(make sure to show during video)
#I used college park as my place to see if it is raining and if it is, it rains in my game :D
WEATHER = ("https://api.open-meteo.com/v1/forecast?latitude=39&longitude=-76.94&daily=precipitation_sum&hourly=temperature_2m&timezone=America%2FNew_York&forecast_days=16")
CROP_INFO = {"wheat": "Wheat", "potato": "Potato", "pumpkin": "Pumpkin", "corn": "Corn",}

def forecast():
    """This uses the api to find out the weather here at college park and puts it into the game"""
    try:
        data = requests.get(WEATHER, timeout=5).json()
        return data["daily"]["precipitation_sum"]
    except Exception:
        return None

def is_it_raining(forecast, day):
    """Checks if its raining here and puts it in the game """
    if forecast is None or day > len(forecast):
        return False
    return forecast[day - 1] > 0

def crop_info(crop_name):
    if crop_name not in CROP_INFO:
        raise ValueError(f"I don't have info on '{crop_name}' as it is not in this game please ( try 'info wheat'")
#to pull from wiki you need to use the name User-Agent
    headers = {"User-Agent": "Rijool final project"}
    url = "https://en.wikipedia.org/wiki/" + CROP_INFO[crop_name]
#Used slide show for week 12 for this as it showed me word of word how to do this part :D
    try:
        resp = requests.get(url, headers=headers)
    except Exception:
        raise ValueError("Wikipedia is not working at the moment :(((")
    soup = BeautifulSoup(resp.text, "html.parser")
# p for the paragraphs the slides showed a because it was showing links
    paragraphs = soup.findAll("p")
    for paragraph in paragraphs:
        text = paragraph.text.strip()
        if len(text) > 50:
            return text[:300] + "..."
    raise ValueError("Couldn't find anything about that crop")

class player:
    """This is the user/farmer playing the game
    name is the name of the user/farmer
    money is the money counted they have
    day is for the current day
    field shows which crops they have planted on there field so far 
    field harvested is to show what plants they already have harvested
    and lastly sales made is to show the profit and sales they made """
    
    def __init__(self, name, money=30):
        self.name = name
        self.money = money
        self.day = 1
        self.field =[]
        self.field_harvested = {}
        self.sales_made = []
        
    def plant(self, crop_name):
        """buys the plants the crop the user wanted """
        if crop_name not in CROPS_NAME:
           raise ValueError(f'"{crop_name}" is not a crop in this game :(). Type "shop" to see crops. :D')
        crop = CROPS_NAME[crop_name]()
        if crop.cost > self.money:
            raise ValueError(f"You do not have enough money yet! :( {crop_name} costs ${crop.cost}, you have ${self.money}.")
        self.money -= crop.cost
        self.field.append(crop)
        return crop
    
    def water_all(self):
        """ waters all the crops"""
        for crop in self.field:
            crop.water()
                    
    def harvest(self):
        """This sells any crops which are ready"""
        still_growing = []
        earned = 0
        for crop in self.field:
            if crop.crop_ready():
                earned += crop.selling_prices
                self.sales_made.append((self.day, crop.name, crop.selling_prices))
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
        """This ends the day and makes each crop grow by 1 day"""
        for crop in self.field:
            crop.grow()
        self.day += 1
    
    
#I used our energy homework for this whole part as it was basically the same thing
class FarmDB:
    """Just like the other hw this is the sql database for the users/players sales"""
    def __init__(self, sales):
        self.conn = sqlite3.connect(":memory:")
        self.read(sales)

    def __del__(self):
        try:
            self.conn.close()
        except:
            pass

    def read(self, sales):
        cursor = self.conn.cursor()
        cq = ("CREATE TABLE sales (day integer, crop text, money integer)")
        cursor.execute(cq)
        iq = ("INSERT INTO sales VALUES (?,?,?)")
        for day, crop, money in sales:
            cursor.execute(iq, (day, crop, money))
        self.conn.commit()

    def money_by_crop(self, crop):
        cursor = self.conn.cursor()
        sq = ("SELECT money FROM sales WHERE crop=?")
        cursor.execute(sq, (crop,))
        rows = cursor.fetchall()
        total = 0
        for row in rows:
            total += row[0]
        return total

    def sales_table(self):
        cursor = self.conn.cursor()
        sq = ("SELECT day, crop, money FROM sales")
        cursor.execute(sq)
        rows = cursor.fetchall()
        return pd.DataFrame(rows, columns=["day", "crop", "money"])

def show_stats(sales):
    if len(sales) == 0:
        print("You do not have any sales yet. Please harvest something first! :DDD")
        return
    db = FarmDB(sales)
    print("Money earned per crop:")
    for crop_name in CROPS_NAME:
        total = db.money_by_crop(crop_name)
        if total > 0:
            print(f"{crop_name}: ${total}")
    df = db.sales_table()
    by_day = df.groupby("day")["money"].sum()
    print("Money earned per day:")
    for day, money in by_day.items():
        print(f"Day {day}: ${money}")
    print(f"Total: ${df['money'].sum()}")
expressions = r"^([a-z]+)(\s+([a-z]+))?$"


def show_help():
    print("Commands:")
    print("shop            shows what you can plant")
    print("plant <crop>    plant a crop, for example: plant pumpkin")
    print("water           waters every crop you have")
    print("field           shows your crops")
    print("harvest         pick and sell ready crops")
    print("info <crop>     learn about the crops (this is from Wikipedia)")
    print("stats           see how much money you made over the course of the game!!!")
    print("sleep           go to the next day")
    print("quit            end the game :( ")
    
rain_forecast = forecast()
if rain_forecast is None:
    print("(Couldn't load the weather :( ))")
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
                if is_it_raining(rain_forecast, farm_owner.day):
                    farm_owner.water_all()
                    print("It's raining YIPPIEEEE! Your crops got watered for free.")
                else:
                    print("No rain today :((( ). Don't forget to water ur crops :D !")
            elif action == "info":                                          # ← NEW
                if crop_name is None:
                    raise ValueError("what crop are you trying to get info on? Try 'info corn'.")
                print(crop_info(crop_name))
            elif action == "stats":                                         # ← NEW
                show_stats(farm_owner.sales_made)
            elif action == "quit":
                break
            else:
                raise ValueError(f'"{action}" is not a command. Type "help".')
        except ValueError as error:
            print(f"{error}")
    print(f"Game over! {farm_owner.name} finished with ${farm_owner.money}.")
    print(f"Harvested: {farm_owner.field_harvested}")

#got all of this from the tuition homework and the energy homework as well
def parse_args(arglist):
    parser = ArgumentParser()
    parser.add_argument("--name", default="Farmer", help="the farmer's/users name")
    parser.add_argument("--days",type=int, default=7, help="how many days the game lasts")
    return parser.parse_args(arglist)


if __name__ == "__main__":
    args = parse_args(sys.argv[1:])
    if args.days < 1:
        print("The game needs at least 1 day. Try --days 7")
    else:
        play(player(args.name), args.days)