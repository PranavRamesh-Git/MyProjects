import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI"))
db = client[os.getenv("MONGO_DB")]

recipes = db["recipes"]
cooking_attempts = db["my_recipe"]
meal_plans = db["meal_plans"]
events = db["events"]
