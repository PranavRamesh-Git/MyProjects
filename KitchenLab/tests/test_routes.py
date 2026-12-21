import pytest
from bson import ObjectId


# BASIC ROUTES

@pytest.mark.parametrize("route", [
    "/",
    "/createRecipes",
    "/ask_KitcheLabAI"
])
def test_pages(client, route):

    response = client.get(route)

    assert response.status_code == 200


def test_invalid_route(client):

    response = client.get("/randomPage")

    assert response.status_code == 404


# EMPTY COOKBOOK

def test_empty_cookbook(client, test_collection):

    response = client.get("/")

    assert response.status_code == 200

    assert test_collection.count_documents({}) == 0

    assert b"No recipes found" in response.data


# DISPLAY RECIPES

def test_cookbook(client, sample_recipes):

    response = client.get("/")

    assert response.status_code == 200

    assert b"Pasta" in response.data

    assert b"Dosa" in response.data

    assert b"Chicken Curry" in response.data


# SEARCH

def test_search(client, sample_recipes):

    response = client.get(
        "/",
        query_string={"search": "pasta"}
    )

    assert response.status_code == 200

    assert b"Pasta" in response.data

    assert b"Dosa" not in response.data

    assert b"Chicken Curry" not in response.data


# CUISINE FILTER

def test_cuisine_filter(client, sample_recipes):

    response = client.get(
        "/",
        query_string={"cuisine": "Indian"}
    )

    assert response.status_code == 200

    assert b"Dosa" in response.data

    assert b"Chicken Curry" in response.data

    assert b"Pasta" not in response.data


# CATEGORY FILTER

def test_category_filter(client, sample_recipes):

    response = client.get(
        "/",
        query_string={"category": "vegetarian"}
    )

    assert response.status_code == 200

    assert b"Pasta" in response.data

    assert b"Dosa" in response.data

    assert b"Chicken Curry" not in response.data


# FAVOURITES FILTER

def test_favourite_filter(client, sample_recipes):

    response = client.get(
        "/",
        query_string={"myfav": "myfavSelected"}
    )

    assert response.status_code == 200

    assert b"Pasta" in response.data

    assert b"Chicken Curry" in response.data

    assert b"Dosa" not in response.data


# SORTING

def test_sorting_calories(client, sample_recipes):

    response = client.get(
        "/",
        query_string={"orderby": "calories"}
    )

    html = response.get_data(as_text=True)

    assert response.status_code == 200

    assert html.index("Dosa") < html.index("Pasta")

    assert html.index("Pasta") < html.index("Chicken Curry")


# PAGINATION

def test_pagination(client, test_collection, recipe_data):

    recipes = []

    for i in range(1, 26):

        recipe = recipe_data.copy()

        recipe["name"] = f"Recipe {i:02d}"

        recipes.append(recipe)

    test_collection.insert_many(recipes)

    response = client.get(
        "/",
        query_string={"page": 2}
    )

    assert response.status_code == 200

    assert b"Recipe 11" in response.data

    assert b"Recipe 20" in response.data

    assert b"Recipe 01" not in response.data

    assert b"Recipe 21" not in response.data


# DELETE RECIPE

def test_delete_recipe(client, sample_recipes):

    recipe = sample_recipes.find_one({
        "name": "Pasta"
    })

    response = client.delete(
        "/api/deleteRecipe",
        json={"id": str(recipe["_id"])}
    )

    assert response.status_code == 200

    assert sample_recipes.find_one({
        "_id": recipe["_id"]
    }) is None

    assert sample_recipes.count_documents({}) == 2


# DELETE NONEXISTENT RECIPE

def test_delete_missing_recipe(client):

    response = client.delete(
        "/api/deleteRecipe",
        json={"id": str(ObjectId())}
    )

    assert response.status_code == 404


# DELETE INVALID ID

def test_delete_invalid_id(client):

    response = client.delete(
        "/api/deleteRecipe",
        json={"id": "invalid"}
    )

    assert response.status_code == 400


# UNSUPPORTED HTTP METHOD

def test_delete_invalid_method(client):

    response = client.get("/api/deleteRecipe")

    assert response.status_code == 405