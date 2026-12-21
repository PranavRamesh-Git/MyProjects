from flask import Flask,redirect,render_template,flash,url_for,jsonify,request
import re
from dotenv import load_dotenv
import os
from flask_wtf import CSRFProtect 
from db import client,recipes
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import math
from datetime import datetime,timezone
from bson import ObjectId
from pymongo.errors import PyMongoError
import csv
import io
from pymongo import UpdateOne
from pymongo.errors import BulkWriteError
import json
from google import genai
from recipe_schema import Recipe
from recipe_ai import generate_recipe,format_recipe
from google.genai.errors import APIError
from pydantic import ValidationError
load_dotenv()

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = os.environ["FLASK_SECRET_KEY"]

csrf = CSRFProtect(app)



#mealdb 

BASE_URL = "https://dummyjson.com/recipes"


api_session = requests.Session()

retry_strategy = Retry(
    total=3,
    backoff_factor=0.5,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

adapter = HTTPAdapter(max_retries=retry_strategy)

api_session.mount("https://", adapter)


@app.route("/")
def my_cookbook():
    per_page = 10
    page = request.args.get('page',1,type=int)
    offset = per_page * (page - 1)
    search = request.args.get('search','').strip()
    category = request.args.getlist('category')
    mealtime = request.args.getlist('meal_time')
    cuisine = request.args.getlist('cuisine')

    fav = request.args.get('myfav','')
    orderby = request.args.get("orderby", "")
    query = {}

    if search:
        query["$or"] = [
            {"name": {"$regex": re.escape(search), "$options": "i" }},
            {"cuisine": {"$regex": re.escape(search), "$options": "i"}}
        ]
    if category:
        query["meal_category"] = {"$in": category}

    if mealtime:
        query["meal_time"] = {"$in": mealtime}

    if cuisine:
        query["cuisine"] = {"$in": cuisine}

    if fav == "myfavSelected":
        query["is_favourite"] = True

    all_recipes = recipes.find(query)

    if orderby == "calories":
        all_recipes = all_recipes.sort("calories_per_serving",1)
    elif orderby == "time":
        all_recipes = all_recipes.sort("total_time_minutes", 1)
    elif orderby == "added_time_new":
        all_recipes = all_recipes.sort("created_at", -1)
    elif orderby == "added_time_old":
        all_recipes = all_recipes.sort("created_at", 1)
    else:
        all_recipes = all_recipes.sort([("name", 1), ("_id", 1)])


    total_recipes = recipes.count_documents(query)
    total_pages = max(1, math.ceil(total_recipes / per_page))

    page = max(1, min(page, total_pages))

    offset = per_page * (page - 1)

    all_recipes = all_recipes.skip(offset).limit(per_page)    
    cuisines = list(recipes.distinct("cuisine"))
    categories = list(recipes.distinct("meal_category"))
    meal_time = list(recipes.distinct("meal_time"))
    external_recipes = list(recipes.distinct("external_id", {"source": "dummyjson"}))
    return render_template('home.html',all_recipes=all_recipes,cuisines=cuisines,categories=categories,meal_time=meal_time,section_name="my_cookbook",total_pages=total_pages,total_recipes=total_recipes,page=page,external_recipes=external_recipes)

@app.route("/createRecipes", methods=["GET", "POST"])
def create_recipe():

    if request.method == "POST":

        name = request.form.get('recipe-name', '').strip()
        cuisine = request.form.get('new-cuisine', '').strip() or request.form.get('recipe-cuisine', '').strip()
        difficulty = request.form.get('difficulty_level', '').strip()

        meal_category = request.form.getlist('category')
        meal_time = request.form.getlist('meal_time')

        servings = request.form.get('servings', type=int)
        recipe_by = request.form.get('recipe_by', '').strip() or None
        calories_per_serving = request.form.get('calories', type=int)
        total_time_minutes = request.form.get('total_time_minutes', type=int)
        fridge_life_days = request.form.get('fridge_life_days', type=int)

        freezer_value = request.form.get('freezer_friendly')
        freezer_friendly = None if freezer_value is None else freezer_value == "True"

        is_favourite = "is_favourite" in request.form
        is_my_recipe = "is_my_recipe" in request.form

        instructions = [i.strip() for i in request.form.getlist('instructions') if i.strip()]

        ingredient_name = request.form.getlist('ingredient-name')
        ingredient_specifications = request.form.getlist('ingredient-specification')
        ingredient_quantity = request.form.getlist('ingredient-quantity')
        ingredient_unit = request.form.getlist('ingredient-unit')

        ingredients = []

        if not name or not cuisine:
            flash("Recipe name and cuisine are required", "error")
            return redirect(url_for('create_recipe'))

        if not (len(ingredient_name) == len(ingredient_specifications) == len(ingredient_quantity) == len(ingredient_unit)):
            flash("Invalid ingredient data", "error")
            return redirect(url_for('create_recipe'))

        for ing_name, specification, quantity, unit in zip(ingredient_name, ingredient_specifications, ingredient_quantity, ingredient_unit):

            try:
                quantity = float(quantity) if quantity.strip() else None

                if quantity is not None and (not math.isfinite(quantity) or quantity < 0):
                    raise ValueError

            except ValueError:
                flash("Invalid ingredient quantity", "error")
                return redirect(url_for('create_recipe'))

            if not ing_name.strip():
                flash("Ingredient name is required", "error")
                return redirect(url_for('create_recipe'))

            ingredients.append({
                "name": ing_name.strip(),
                "specification": specification.strip() or None,
                "quantity": quantity,
                "unit": unit.strip() or None
            })

        recipes.insert_one({
            'name': name,
            'cuisine': cuisine,
            'difficulty': difficulty,
            'meal_category': meal_category,
            'meal_time': meal_time,
            'recipe_from': recipe_by,
            'servings': servings,
            'calories_per_serving': calories_per_serving,
            'total_time_minutes': total_time_minutes,
            'fridge_life_days': fridge_life_days,
            'freezer_friendly': freezer_friendly,
            'ingredients': ingredients,
            'instructions': instructions,
            'is_favourite': is_favourite,
            'is_my_recipe': is_my_recipe,
            'created_at': datetime.now(timezone.utc)
        })

        flash("Recipe added successfully!", "success")
        return redirect(url_for('my_cookbook'))

    cuisines = list(recipes.distinct("cuisine"))
    categories = list(recipes.distinct("meal_category"))
    meal_time = list(recipes.distinct("meal_time"))

    return render_template('home.html', section_name='create_recipe',cuisines=cuisines, meal_time=meal_time,categories=categories)

@app.route("/DiscoverRecipes")
def discover_recipes():

    search_new = request.args.get('search_new', '').strip()
    page = max(1, request.args.get('page', 1, type=int))
    per_page = 10

    discovered_recipes = []
    external_recipes = []
    total_recipes = 0
    total_pages = 1

    params = {
        "limit": per_page,
        "skip": (page - 1) * per_page
    }

    try:
        if search_new:
            params["q"] = search_new
            response = api_session.get(f"{BASE_URL}/search", params=params, timeout=10)
        else:
            response = api_session.get(BASE_URL, params=params, timeout=10)

        response.raise_for_status()
        data = response.json()

        discovered_recipes = data.get("recipes", [])
        total_recipes = data.get("total", 0)
        total_pages = max(1, math.ceil(total_recipes / per_page))

        external_recipes = list(recipes.distinct("external_id", {"source": "dummyjson"}))

        if page > total_pages:
            return redirect(url_for("discover_recipes", search_new=search_new, page=total_pages))

    except requests.exceptions.RequestException:
        flash("Unable to retrieve recipes, try again later", "error")

    return render_template("home.html", section_name="discover_recipes",discovered_recipes=discovered_recipes,page=page, total_pages=total_pages,total_recipes=total_recipes,external_recipes=external_recipes)



@app.route('/api/deleteRecipe', methods=["DELETE"])
def delete_recipe():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    id = data.get("id")

    if not ObjectId.is_valid(id):
        return jsonify({"error": "Invalid recipe ID"}), 400

    result = recipes.delete_one({"_id": ObjectId(id)})

    if result.deleted_count == 0:
        flash("Unable to find recipe", "error")
        return jsonify({"error": "Recipe not found"}), 404

    flash("Recipe deleted successfully", "success")

    return jsonify({
        "success": "Recipe deleted successfully"
    }), 200


@app.route("/api/addRecipe", methods=["POST"])
def add_recipe():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    source = data.get("source")

    if source == "dummyjson":

        try:
            id = int(data.get("id"))
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid recipe ID"}), 400

        if id <= 0:
            return jsonify({"error": "Invalid recipe ID"}), 400

        try:
            response = api_session.get(
                f"{BASE_URL}/{id}",
                timeout=10
            )

            if response.status_code == 404:
                return jsonify({"error": "Recipe does not exist"}), 404

            response.raise_for_status()
            data_recipes = response.json()

        except requests.exceptions.RequestException:
            return jsonify({"error": "Unable to retrieve recipe"}), 502

        ingredients = []

        for i in data_recipes.get("ingredients", []):
            ingredients.append({
                "name": i,
                "specification": None,
                "quantity": None,
                "unit": None
            })

        recipe = {
            "name": data_recipes["name"],
            "cuisine": data_recipes.get("cuisine"),
            "difficulty": data_recipes.get("difficulty"),
            "meal_category": [
                tag.lower()
                for tag in data_recipes.get("tags", [])
            ],
            "meal_time": [
                meal.lower()
                for meal in data_recipes.get("mealType", [])
            ],
            "recipe_from": "DummyJSON",
            "servings": data_recipes.get("servings"),
            "calories_per_serving": data_recipes.get("caloriesPerServing"),
            "total_time_minutes": (
                data_recipes.get("prepTimeMinutes", 0)
                + data_recipes.get("cookTimeMinutes", 0)
            ),
            "fridge_life_days": None,
            "freezer_friendly": None,
            "ingredients": ingredients,
            "instructions": data_recipes.get("instructions", []),
            "external_id": id
        }

        query = {
            "source": source,
            "external_id": id
        }

    elif source == "KitchenLabAI":

        try:
            recipe = Recipe.model_validate(data.get("recipe")).model_dump()

        except ValidationError:
            return jsonify({"error": "Invalid AI recipe data"}), 400

        query = {
            "source": source,
            "name": recipe["name"],
            "cuisine": recipe["cuisine"]
        }

    else:
        return jsonify({"error": "Invalid recipe source"}), 400

    # Common fields for both sources

    recipe["is_favourite"] = False
    recipe["is_my_recipe"] = False
    recipe["source"] = source
    recipe["created_at"] = datetime.now(timezone.utc)

    try:
        result = recipes.update_one(query,{"$setOnInsert": recipe},upsert=True)

    except PyMongoError:
        return jsonify({"error": "Unable to add recipe"}), 500

    if result.upserted_id is None:
        return jsonify({
            "success": "Recipe already in cookbook"
        }), 200

    flash("Recipe added to cookbook!", "success")

    return jsonify({
        "success": "Added recipe to cookbook"
    }), 201

    
@app.route('/editRecipe/<recipe_id>',methods=["GET","POST"])
def edit_recipe(recipe_id):
    if not ObjectId.is_valid(recipe_id):
        flash("Invalid recipe id", "error")
        return redirect(url_for('my_cookbook'))

    recipe = recipes.find_one({"_id":ObjectId(recipe_id)})
    if not recipe:
        flash("UNABLE TO FIND RECIPE !!","error")
        return redirect(url_for('my_cookbook'))

    if request.method == "POST":
        name = request.form.get('recipe-name', '').strip()
        cuisine = request.form.get('new-cuisine', '').strip() or request.form.get('recipe-cuisine', '').strip()
        difficulty = request.form.get('difficulty_level', '').strip()

        meal_category = request.form.getlist('category')
        meal_time = request.form.getlist('meal_time')

        servings = request.form.get('servings', type=int)
        recipe_by = request.form.get('recipe_by', '').strip() or None
        calories_per_serving = request.form.get('calories', type=int)
        total_time_minutes = request.form.get('total_time_minutes', type=int)
        fridge_life_days = request.form.get('fridge_life_days', type=int)

        freezer_value = request.form.get('freezer_friendly')
        freezer_friendly = None if freezer_value is None else freezer_value == "True"

        is_favourite = "is_favourite" in request.form
        is_my_recipe = "is_my_recipe" in request.form

        instructions = [i.strip() for i in request.form.getlist('instructions') if i.strip()]

        ingredient_name = request.form.getlist('ingredient-name')
        ingredient_specifications = request.form.getlist('ingredient-specification')
        ingredient_quantity = request.form.getlist('ingredient-quantity')
        ingredient_unit = request.form.getlist('ingredient-unit')

        ingredients = []

        if not name or not cuisine:
            flash("Recipe name and cuisine are required", "error")
            return redirect(url_for('create_recipe'))

        if not (len(ingredient_name) == len(ingredient_specifications) == len(ingredient_quantity) == len(ingredient_unit)):
            flash("Invalid ingredient data", "error")
            return redirect(url_for('create_recipe'))

        for ing_name, specification, quantity, unit in zip(ingredient_name, ingredient_specifications, ingredient_quantity, ingredient_unit):

            try:
                quantity = float(quantity) if quantity.strip() else None

                if quantity is not None and (not math.isfinite(quantity) or quantity < 0):
                    raise ValueError

            except ValueError:
                flash("Invalid ingredient quantity", "error")
                return redirect(url_for('create_recipe'))

            if not ing_name.strip():
                flash("Ingredient name is required", "error")
                return redirect(url_for('create_recipe'))

            ingredients.append({
                "name": ing_name.strip(),
                "specification": specification.strip() or None,
                "quantity": quantity,
                "unit": unit.strip() or None
            })

        recipe_data = {
            'name': name,
            'cuisine': cuisine,
            'difficulty': difficulty,
            'meal_category': meal_category,
            'meal_time': meal_time,
            'recipe_from': recipe_by,
            'servings': servings,
            'calories_per_serving': calories_per_serving,
            'total_time_minutes': total_time_minutes,
            'fridge_life_days': fridge_life_days,
            'freezer_friendly': freezer_friendly,
            'ingredients': ingredients,
            'instructions': instructions,
            'is_favourite': is_favourite,
            'is_my_recipe': is_my_recipe
        }

        result = recipes.update_one(
            {"_id": ObjectId(recipe_id)},
            {
                "$set": recipe_data,
                "$currentDate": {"updated_at": True}
            }
        )

        if result.matched_count == 0:
            flash("Recipe not found", "error")
        else:
            flash("Recipe updated successfully!", "success")

        return redirect(url_for('my_cookbook'))   

    cuisines = list(recipes.distinct("cuisine"))
    categories = list(recipes.distinct("meal_category"))
    meal_time = list(recipes.distinct("meal_time"))

    return render_template('edit_form.html',cuisines=cuisines,categories=categories,meal_time=meal_time,recipe=recipe)  

@app.route("/importRecipes", methods=["POST"])
def import_recipes():

    file = request.files.get("recipe_csv")

    if not file or not file.filename:
        flash("Please select a CSV file", "error")
        return redirect(url_for("my_cookbook"))

    if not file.filename.lower().endswith(".csv"):
        flash("Only CSV files are allowed", "error")
        return redirect(url_for("my_cookbook"))

    try:

        content = file.read(2 * 1024 * 1024 + 1)

        if len(content) > 2 * 1024 * 1024:
            flash("CSV file exceeds 2 MB", "error")
            return redirect(url_for("my_cookbook"))

        content = content.decode("utf-8-sig")

        csv_file = io.StringIO(content)

        reader = csv.DictReader(csv_file, strict=True)

        required_columns = {
            "name",
            "cuisine",
            "difficulty",
            "servings",
            "calories_per_serving",
            "total_time_minutes",
            "meal_category",
            "meal_time",
            "ingredients",
            "instructions"
        }

        if not required_columns.issubset(reader.fieldnames or []):
            flash("Invalid CSV columns", "error")
            return redirect(url_for("my_cookbook"))

        operations = []
        errors = []
        seen = set()
        duplicate_rows = 0

        for row_number, row in enumerate(reader, start=2):

            try:

                if None in row or any(
                    row[column] is None
                    for column in required_columns
                ):
                    raise ValueError("Invalid number of columns")

                name = row["name"].strip()
                cuisine = row["cuisine"].strip()
                difficulty = row["difficulty"].strip()

                servings = int(row["servings"])
                calories = int(row["calories_per_serving"])
                total_time = int(row["total_time_minutes"])

                if not name or not cuisine:
                    raise ValueError("Name and cuisine are required")

                if difficulty not in [
                    "Beginner",
                    "Intermediate",
                    "Advanced"
                ]:
                    raise ValueError("Invalid difficulty level")

                if servings < 1 or calories < 0 or total_time < 0:
                    raise ValueError("Invalid numeric values")

                meal_category = [
                    tag.strip().lower()
                    for tag in row["meal_category"].split(";")
                    if tag.strip()
                ]

                meal_time = [
                    tag.strip().lower()
                    for tag in row["meal_time"].split(";")
                    if tag.strip()
                ]

                instructions = [
                    instruction.strip()
                    for instruction in row["instructions"].split(";")
                    if instruction.strip()
                ]

                if not instructions:
                    raise ValueError("Instructions are required")

                # Parse and validate ingredients

                raw_ingredients = json.loads(row["ingredients"])

                if not isinstance(raw_ingredients, list):
                    raise ValueError("Ingredients must be a list")

                if not raw_ingredients:
                    raise ValueError("Ingredients are required")

                ingredients = []

                for ingredient in raw_ingredients:

                    if not isinstance(ingredient, dict):
                        raise ValueError("Invalid ingredient format")

                    ing_name = ingredient.get("name")
                    specification = ingredient.get("specification")
                    quantity = ingredient.get("quantity")
                    unit = ingredient.get("unit")

                    if not isinstance(ing_name, str) or not ing_name.strip():
                        raise ValueError("Ingredient name is required")

                    if quantity is not None:

                        if type(quantity) not in (int, float):
                            raise ValueError("Invalid ingredient quantity")

                        if not math.isfinite(quantity) or quantity < 0:
                            raise ValueError("Invalid ingredient quantity")

                        quantity = float(quantity)

                    if specification is not None and not isinstance(specification, str):
                        raise ValueError("Invalid ingredient specification")

                    if unit is not None and not isinstance(unit, str):
                        raise ValueError("Invalid ingredient unit")

                    ingredients.append({
                        "name": ing_name.strip().lower(),
                        "specification": specification.strip() or None if specification else None,
                        "quantity": quantity,
                        "unit": unit.strip() or None if unit else None
                    })

                # Check for duplicates within the CSV

                recipe_key = (name, cuisine)

                if recipe_key in seen:
                    duplicate_rows += 1
                    continue

                seen.add(recipe_key)

                # Prepare MongoDB document

                recipe_data = {
                    "name": name,
                    "cuisine": cuisine,
                    "difficulty": difficulty,
                    "servings": servings,
                    "calories_per_serving": calories,
                    "total_time_minutes": total_time,
                    "meal_category": meal_category,
                    "meal_time": meal_time,
                    "ingredients": ingredients,
                    "instructions": instructions,
                    "recipe_from": None,
                    "fridge_life_days": None,
                    "freezer_friendly": None,
                    "is_favourite": False,
                    "is_my_recipe": False,
                    "source": "csv",
                    "created_at": datetime.now(timezone.utc)
                }

                # Prepare bulk operation

                operations.append(
                    UpdateOne(
                        {
                            "name": name,
                            "cuisine": cuisine
                        },
                        {
                            "$setOnInsert": recipe_data
                        },
                        upsert=True
                    )
                )

            except (ValueError, TypeError, OverflowError) as e:

                errors.append(f"Row {row_number}: {str(e)}")

        # Execute bulk operations

        if not operations:

            flash("No valid unique recipes to import", "error")

        else:

            result = recipes.bulk_write(
                operations,
                ordered=False
            )

            flash(
                f"{result.upserted_count} recipes imported, "
                f"{result.matched_count} already exist, "
                f"{duplicate_rows} duplicate CSV rows skipped, "
                f"{len(errors)} invalid rows",
                "success"
            )

        for error in errors[:10]:
            flash(error, "error")

    except UnicodeDecodeError:

        flash("Please upload a UTF-8 encoded CSV", "error")

    except csv.Error:

        flash("Invalid CSV format", "error")

    except BulkWriteError as e:

        details = e.details

        flash(
            f"Bulk import encountered errors: "
            f"{details.get('nUpserted', 0)} recipes imported, "
            f"{len(details.get('writeErrors', []))} write errors",
            "error"
        )

        app.logger.exception("Bulk recipe import failed")

    except PyMongoError:

        flash("Database error during import", "error")

        app.logger.exception("Recipe import failed")

    return redirect(url_for("my_cookbook"))


@app.route("/api/bulkDeleteRecipes", methods=["DELETE"])
def bulk_delete_recipes():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    ids = data.get("ids", [])

    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "No recipes selected"}), 400

    if len(ids) > 500:
        return jsonify({"error": "Too many recipes selected"}), 400

    recipe_ids = []

    for recipe_id in ids:

        if not isinstance(recipe_id, str) or not ObjectId.is_valid(recipe_id):
            return jsonify({"error": "Invalid recipe ID"}), 400

        recipe_ids.append(ObjectId(recipe_id))

    recipe_ids = list(set(recipe_ids))

    try:

        result = recipes.delete_many({
            "_id": {"$in": recipe_ids}
        })

        flash(
            f"{result.deleted_count} recipes deleted successfully",
            "success"
        )

        return jsonify({
            "success": "Bulk deletion completed",
            "deleted_count": result.deleted_count
        }), 200

    except PyMongoError:

        app.logger.exception("Bulk recipe deletion failed")

        return jsonify({
            "error": "Unable to delete recipes"
        }), 500


@app.route("/ask_KitcheLabAI", methods=["GET", "POST"])
def ai_recipes():

    ai_recipes_list = []
    ai_search = ""
    mode = "generate"

    if request.method == "POST":

        ai_search = request.form.get("ask_ai", "").strip()
        mode = request.form.get("mode", "generate")

        if not ai_search:
            flash("Please enter a recipe or description", "error")

        elif len(ai_search) > 10000:
            flash("Recipe input is too long", "error")

        else:
            try:
                if mode == "generate":
                    ai_recipes_list = generate_recipe(ai_search)
                flash(
                    f"{len(ai_recipes_list)} recipe(s) prepared successfully!",
                    "success"
                )

            except ValidationError:
                flash("AI returned invalid recipe data", "error")

            except APIError as e:
                if e.code == 429:
                    flash("AI usage limit reached", "error")
                else:
                    flash("AI service unavailable", "error")

            except ValueError:
                flash("Unable to prepare recipes", "error")

    return render_template("home.html",section_name="ai_recipes",ai_recipes_list=ai_recipes_list,ai_search=ai_search,mode=mode)


@app.route("/importAIRecipes", methods=["POST"])
def importAIRecipes():

    recipe_input = request.form.get("format_recipe", "").strip()

    if not recipe_input or len(recipe_input) > 10000:
        flash("Invalid recipe input", "error")
        return redirect(url_for("my_cookbook"))

    added = 0
    duplicates = 0

    try:
        ai_recipes_list = format_recipe(recipe_input)

        for recipe in ai_recipes_list:

            recipe["is_favourite"] = False
            recipe["is_my_recipe"] = False
            recipe["source"] = "ai_import"
            recipe["created_at"] = datetime.now(timezone.utc)

            result = recipes.update_one(
                {
                    "name": recipe["name"],
                    "cuisine": recipe["cuisine"]
                },
                {"$setOnInsert": recipe},
                upsert=True
            )

            if result.upserted_id is not None:
                added += 1
            else:
                duplicates += 1

        flash(
            f"{added} recipes imported, {duplicates} duplicates skipped",
            "success"
        )

    except ValidationError:
        flash("Invalid AI recipe data", "error")

    except APIError:
        flash("AI service unavailable", "error")

    except ValueError:
        flash("Unable to prepare recipes", "error")

    except PyMongoError:
        flash(f"Import interrupted after adding {added} recipes", "error")

    return redirect(url_for("my_cookbook"))






@app.route("/test-DB")
def test_mongoDB():
    client.admin.command("ping")
    return "mongodb connection successful"

if __name__ == "__main__":
    app.run(host='0.0.0.0',debug=True)