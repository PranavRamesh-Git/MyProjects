from recipe_schema import Ingredient,Recipe,RecipeResponse
from pydantic import ValidationError
import pytest

def test_Ingredients(client):
    ingredient = Ingredient(
        name="ONION",
        specification="finely chopped",
        quantity=0.5,
        unit="kilograms"
    )

    assert ingredient.name == "onion"
    assert ingredient.unit == "kg"
    
def test_negative_quantity():

    with pytest.raises(ValidationError) as exc_info:

        Ingredient(
            name="Sugar",
            specification=None,
            quantity=-10,
            unit="g"
        )

    errors = exc_info.value.errors()

    print(errors)

    assert len(errors) == 1
    assert errors[0]["loc"] == ("quantity",)
    assert errors[0]["type"] == "greater_than_equal"
    assert errors[0]["input"] == -10

def test_blank_ingredient_name():
    with pytest.raises(ValidationError) as exc_info:
        Ingredient(name = " ",specification=None,quantity=10,unit="tbsp")

    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ("name",)
    assert errors[0]["type"] == "string_too_short"


def test_invalid_quantity_type():
    with pytest.raises(ValidationError) as exc_info:
        ingredient = Ingredient(name="Paneer",specification="Low-fat",quantity="milkymist",unit="g")
    errors = exc_info.value.errors()
    print(errors)
    assert errors[0]["loc"] == ("quantity",)

def test_null_quantity():

    ingredient = Ingredient(name="coriander",specification="chopped finely ",quantity=None,unit=None)

    assert ingredient.quantity == None

@pytest.mark.parametrize("unit,expected",[
    ("gram", "g"),
    ("grams", "g"),
    ("kilograms", "kg"),
    ("teaspoon", "tsp"),
    ("teaspoons", "tsp"),
    ("tablespoon", "tbsp"),
    ("tablespoons", "tbsp"),
    ("millilitres", "ml"),
    ("milliliters", "ml")
])
def test_ingredients_unit(unit,expected):
    ingredient = Ingredient(name="tomato puree",specification=None,quantity=1,unit=unit)

    assert ingredient.unit == expected

@pytest.mark.parametrize("name,expected",[
    ("ONION","onion"),
    ("Garlic","garlic"),
    ("Bell Pepper","bell pepper")
])
def test_ingredient_name(name,expected):
    ingredient = Ingredient(name=name,specification=None,quantity=None,unit=None)

    assert ingredient.name == expected

@pytest.mark.parametrize("quantity, expected_error", [
    (-10, "greater_than_equal"),
    (-0.5, "greater_than_equal"),
    ("milkymist", "float_parsing"),
    ("abc", "float_parsing"),
    (float("inf"), "finite_number"),
    (float("nan"), "finite_number")
])
def test_invalid_quantity(quantity, expected_error):

    with pytest.raises(ValidationError) as exc_info:

        Ingredient(
            name="Sugar",
            specification=None,
            quantity=quantity,
            unit="g"
        )

    errors = exc_info.value.errors()

    assert errors[0]["loc"] == ("quantity",)
    assert errors[0]["type"] == expected_error