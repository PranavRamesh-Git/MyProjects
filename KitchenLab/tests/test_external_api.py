from unittest.mock import Mock
import app as app_module


def test_discover_recipes(client, monkeypatch):

    mock_response = Mock()

    mock_response.status_code = 200

    mock_response.json.return_value = {
        "recipes": [
            {
                "id": 1,
                "name": "Margherita Pizza",
                "cuisine": "Italian",
                "difficulty": "Easy",
                "servings": 4,
                "caloriesPerServing": 300,
                "prepTimeMinutes": 15,
                "cookTimeMinutes": 20,
                "tags": ["Pizza"],
                "mealType": ["Dinner"],
                "ingredients": ["Flour", "Tomatoes", "Cheese"],
                "instructions": ["Prepare dough", "Bake pizza"]
            }
        ],
        "total": 1,
        "skip": 0,
        "limit": 10
    }

    mock_get = Mock(return_value=mock_response)

    monkeypatch.setattr(
        app_module.api_session,
        "get",
        mock_get
    )

    response = client.get("/DiscoverRecipes")

    assert response.status_code == 200

    assert b"Margherita Pizza" in response.data

    mock_get.assert_called_once()