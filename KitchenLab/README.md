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
## SCREENSHOTS OF WORKING APPLICATION

<img width="1001" height="1218" alt="image" src="https://github.com/user-attachments/assets/f69eb7c2-0fa5-421b-9e8f-5cbaf889d15f" />


<img width="859" height="710" alt="image" src="https://github.com/user-attachments/assets/bb3cb27d-fc61-434a-8d0b-e65ffa6b510b" />


<img width="998" height="1575" alt="image" src="https://github.com/user-attachments/assets/a3385cb4-98cf-4438-b5ce-8095938bb451" />


<img width="1019" height="1136" alt="image" src="https://github.com/user-attachments/assets/c1dc269a-5b67-4ad8-8c4a-2002a783ae5b" />


<img width="943" height="784" alt="image" src="https://github.com/user-attachments/assets/937e7b91-5635-4dab-bca0-78eec2745fe7" />


<img width="1737" height="1301" alt="image" src="https://github.com/user-attachments/assets/5e73e1f7-ecbb-42ed-87d9-61828f972174" />


<img width="2862" height="1529" alt="image" src="https://github.com/user-attachments/assets/96f87e05-351d-4c49-a879-9d34476b638d" />


<img width="1615" height="1119" alt="image" src="https://github.com/user-attachments/assets/06d42910-9606-4210-837e-12a06527e652" />


<img width="1676" height="979" alt="image" src="https://github.com/user-attachments/assets/7b0fae9f-6230-4504-8625-a467662e0160" />


<img width="2787" height="1524" alt="image" src="https://github.com/user-attachments/assets/6a671878-555b-4705-b863-9dcc76741c38" />


<img width="2306" height="1579" alt="image" src="https://github.com/user-attachments/assets/39729f91-eb10-49d5-b6ab-7194ecb5c704" />



<img width="1877" height="1584" alt="image" src="https://github.com/user-attachments/assets/d7e21b66-6b7b-40c4-a132-9baebbcb2b86" />


















