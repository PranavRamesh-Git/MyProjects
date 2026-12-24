KitchenLab — AI-Powered Recipe Management System

KitchenLab started as a small project to learn MongoDB with Flask and evolved into a full-stack recipe management application with external API integration, AI-generated recipes, bulk database operations and automated testing.

--Project overview

KitchenLab allows users to maintain a personal cookbook, discover new recipes, create and customize recipes, import recipes in bulk and use generative AI to generate or format recipes into a standardized structure.

--Technology stack

Layer	Technologies
Backend	Python, Flask
Database	MongoDB, PyMongo, MongoDB Compass
Frontend	HTML, CSS, JavaScript, Jinja2
External API	DummyJSON Recipes API
Generative AI	Google Gemini API
Data validation	Pydantic
Security	Flask-WTF, CSRF protection, python-dotenv
Testing	Pytest, Mongomock, unittest.mock
Rate limiting	Flask-Limiter
Additional libraries	Requests, urllib3, CSV, JSON

--Application features

1. My Cookbook
- Display recipes stored in MongoDB.
- Search recipes by name and cuisine.
- Filter by meal category, meal time and cuisine.
- Combine multiple filters.
- Filter favourite recipes.
- Sort by calories, cooking time and date added.
- Paginate recipe results.
- Display ingredients and instructions in a modal.
- Edit and delete recipes.
- Select multiple recipes for bulk deletion.
- Maintain recipe selection across pagination.

2. Create and edit recipes
- Create custom recipes through HTML forms.
- Prepopulate existing recipe values when editing.
- Dynamically add and remove ingredients.
- Dynamically add and remove cooking instructions.
- Insert ingredients or instructions after an existing entry.
- Add new cuisines, meal categories and meal time tags.
- Store ingredient quantities, units and specifications.
- Manage servings, difficulty, calories and cooking duration.
- Maintain creation and modification timestamps.

3.Discover recipes
- Integrate the DummyJSON Recipes REST API.
- Display external recipes.
- Search and paginate external API results.
- Convert external API records into your MongoDB document structure.
- Save external recipes into the personal cookbook.
- Track recipe sources and external IDs.
- Handle duplicate imports.
- Handle API errors, timeouts and retries.

4.KitchenLab AI
- Integrate Google Gemini using its Python SDK.
- Generate recipes from natural-language requests.
- Convert user-provided recipe text into a standardized format.
- Generate multiple recipes from a single prompt.
- Display generated recipes for review.
- Save generated recipes to MongoDB.
- Validate generated data using Pydantic.
- Normalize ingredient names, measurement units and tags.
- Handle invalid AI output and API failures.
- Provide loading feedback during AI requests.


5. CSV import and bulk operations
- Upload CSV files.
- Validate file extensions, size, encoding and required columns.
- Parse CSV records using csv.DictReader.
- Convert CSV data into MongoDB documents.
- Process ingredients and instructions.
- Identify invalid rows.
- Detect duplicate recipes within imports.
- Use bulk upserts to avoid overwriting existing recipes.
- Report successful, duplicate and invalid records.
- Handle partial bulk-write failures.
- Bulk delete selected recipes.

--PROJECT STRUCTURE

```text
├── static
│   ├── css
│   │   └── style.css
│   └── js
│       └── main.js
├── templates
│   ├── base.html
│   ├── edit_form.html
│   └── home.html
├── tests
│   ├── conftest.py
│   ├── test_external_api.py
│   ├── test_recipeSchema.py
│   └── test_routes.py
├── .env.example
├── .gitignore
├── README.md
├── ai_recipe.json
├── app.py
├── db.py
├── practice.py
├── recipe_ai.py
├── recipe_schema.py
├── requirements.txt
└── tree.txt
```
