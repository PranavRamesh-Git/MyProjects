import pytest
import mongomock
import app as app_module

from copy import deepcopy
from datetime import datetime, timezone


# TEST DATABASE

@pytest.fixture
def test_collection(monkeypatch):

    mongo_client = mongomock.MongoClient()

    collection = mongo_client["kitchenlab_test"]["recipes"]

    monkeypatch.setattr(app_module, "recipes", collection)

    yield collection

    mongo_client.close()


# FLASK TEST CLIENT

@pytest.fixture
def client(monkeypatch, test_collection):

    flask_app = app_module.app

    monkeypatch.setitem(
        flask_app.config,
        "TESTING",
        True
    )

    monkeypatch.setitem(
        flask_app.config,
        "WTF_CSRF_ENABLED",
        False
    )

    with flask_app.test_client() as test_client:

        yield test_client


# SAMPLE RECIPE DICTIONARY

@pytest.fixture
def recipe_data():

    return {
        "name": "Pasta",
        "cuisine": "Italian",
        "difficulty": "Beginner",
        "meal_category": ["vegetarian", "quick"],
        "meal_time": ["dinner"],
        "recipe_from": None,
        "servings": 2,
        "calories_per_serving": 400,
        "total_time_minutes": 20,
        "fridge_life_days": None,
        "freezer_friendly": None,
        "ingredients": [
            {
                "name": "pasta",
                "specification": None,
                "quantity": 200,
                "unit": "g"
            }
        ],
        "instructions": [
            "Boil water",
            "Add pasta",
            "Drain pasta"
        ],
        "is_favourite": True,
        "is_my_recipe": False,
        "source": "manual",
        "created_at": datetime.now(timezone.utc)
    }


# POPULATE TEST DATABASE

@pytest.fixture
def sample_recipes(test_collection, recipe_data):

    pasta = deepcopy(recipe_data)

    dosa = deepcopy(recipe_data)

    dosa.update({
        "name": "Dosa",
        "cuisine": "Indian",
        "calories_per_serving": 200,
        "total_time_minutes": 15,
        "meal_category": ["vegetarian"],
        "meal_time": ["breakfast"],
        "is_favourite": False,
        "ingredients": [
            {
                "name": "dosa batter",
                "specification": None,
                "quantity": 200,
                "unit": "ml"
            }
        ],
        "instructions": [
            "Heat the pan",
            "Pour the batter",
            "Cook until golden"
        ]
    })

    chicken = deepcopy(recipe_data)

    chicken.update({
        "name": "Chicken Curry",
        "cuisine": "Indian",
        "calories_per_serving": 500,
        "total_time_minutes": 45,
        "meal_category": ["non-vegetarian"],
        "meal_time": ["lunch", "dinner"],
        "is_favourite": True,
        "ingredients": [
            {
                "name": "chicken",
                "specification": "boneless",
                "quantity": 250,
                "unit": "g"
            }
        ],
        "instructions": [
            "Prepare the ingredients",
            "Cook the chicken with curry spices",
            "Simmer until fully cooked"
        ]
    })

    test_collection.insert_many([
        pasta,
        dosa,
        chicken
    ])

    return test_collection