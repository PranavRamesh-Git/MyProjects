from db import recipes
from bson import ObjectId
from pprint import pprint

pprint(list(recipes.distinct("external_id")))