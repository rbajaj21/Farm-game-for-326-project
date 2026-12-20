#Rijool Bajaj

from farm import Pumpkin, Wheat, Corn, Potato, player, FarmDB,is_it_raining, parse_args
import pytest

def crops_grow_when_watered():
    pumpkin = Pumpkin()
    pumpkin.grow()
    assert pumpkin.days_plants_grew == 0
    pumpkin.water()
    pumpkin.grow()
    assert pumpkin.days_plants_grew == 1
    
def test_crop_readiness():
    wheat = Wheat()
    assert not wheat.crop_ready()
    for day in range(2):
        wheat.water()
        wheat.grow()
    assert wheat.crop_ready()

def test_not_real_crop():
    farmer = player("test")
    with pytest.raises(ValueError):
        farmer.plant("mango")
#I love mangos
        
def test_money():
    farmer = player("testing")
    farmer.plant("wheat")
    assert farmer.money == 26
    assert len(farmer.field) == 1


def test_plant_not_enough_money():
    farmer = player("test", money=7)
    with pytest.raises(ValueError):
        farmer.plant("corn")


def test_harvest():
    farmer = player("test")
    farmer.plant("wheat")
    for day in range(2):
        farmer.water_all()
        farmer.sleep()
    earned = farmer.harvest()
    assert earned == 14
    assert farmer.money == 40
    assert farmer.field_harvested == {"wheat": 1}
    assert farmer.field == []


def test_is_it_raining():
    rain = [0.0, 2.5, 0.0]
    assert is_it_raining(rain, 2)
    assert not is_it_raining(rain, 1)
    assert not is_it_raining(rain, 7)


def test_db():
    sales = [(3, "wheat", 14), (3, "wheat", 14), (5, "potato", 22)]
    db = FarmDB(sales)
    assert db.money_by_crop("wheat") == 28
    assert db.money_by_crop("pumpkin") == 0
    assert db.money_by_crop("potato") == 22


def test_parse_args():
    args = parse_args(["--name", "Rijool", "--days", "14"])
    assert args.name == "Rijool"
    assert args.days == 14