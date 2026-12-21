from typing import Literal
from pydantic import (BaseModel,Field,ConfigDict,field_validator)


class Ingredient(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str = Field(min_length=1)

    specification: str | None

    quantity: float | None = Field(
        ge=0,
        allow_inf_nan=False
    )

    unit: str | None

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value):

        return value.lower()

    @field_validator("unit")
    @classmethod
    def normalize_unit(cls, value):

        if value is None:
            return None

        units = {
            "gram": "g",
            "grams": "g",
            "kilograms": "kg",
            "teaspoon": "tsp",
            "teaspoons": "tsp",
            "tablespoon": "tbsp",
            "tablespoons": "tbsp",
            "millilitres": "ml",
            "milliliters": "ml"
        }

        value = value.lower()

        return units.get(value, value) or None


class Recipe(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str = Field(min_length=1)

    cuisine: str | None

    difficulty: Literal[
        "Beginner",
        "Intermediate",
        "Advanced"
    ] | None

    meal_category: list[str]

    meal_time: list[str]

    recipe_from: str | None

    servings: int | None = Field(gt=0)

    calories_per_serving: int | None = Field(ge=0)

    total_time_minutes: int | None = Field(ge=0)

    fridge_life_days: int | None = Field(ge=0)

    freezer_friendly: bool | None

    ingredients: list[Ingredient] = Field(min_length=1)

    instructions: list[str] = Field(min_length=1)

    @field_validator("meal_category", "meal_time")
    @classmethod
    def normalize_tags(cls, values):

        return list(dict.fromkeys(
            v.strip().lower()
            for v in values
            if v.strip()
        ))

    @field_validator("instructions")
    @classmethod
    def validate_instructions(cls, values):

        if any(not v.strip() for v in values):

            raise ValueError(
                "Instructions cannot be blank"
            )

        return [v.strip() for v in values]

class RecipeResponse(BaseModel):

    recipes: list[Recipe] = Field(min_length=1,max_length=6)