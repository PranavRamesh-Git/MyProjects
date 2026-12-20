from flask import Flask, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


def test_rate_limit_exceeded():

    app = Flask(__name__)

    limiter = Limiter(
        key_func=get_remote_address,
        storage_uri="memory://",
        default_limits=[]
    )

    limiter.init_app(app)

    @app.route("/test")
    @limiter.limit("3 per minute")
    def test_route():

        return jsonify({"message": "success"})

    client = app.test_client()

    for _ in range(3):

        response = client.get("/test")

        assert response.status_code == 200

    response = client.get("/test")

    assert response.status_code == 429



#Test that different clients have independent limits        

def test_separate_client_rate_limits():

    app = Flask(__name__)

    limiter = Limiter(
        key_func=get_remote_address,
        storage_uri="memory://",
        default_limits=[]
    )

    limiter.init_app(app)

    @app.route("/test")
    @limiter.limit("1 per minute")
    def test_route():

        return "OK"

    client = app.test_client()

    ip_a = {"REMOTE_ADDR": "192.0.2.1"}
    ip_b = {"REMOTE_ADDR": "192.0.2.2"}

    response = client.get(
        "/test",
        environ_overrides=ip_a
    )

    assert response.status_code == 200

    response = client.get(
        "/test",
        environ_overrides=ip_a
    )

    assert response.status_code == 429

    response = client.get(
        "/test",
        environ_overrides=ip_b
    )

    assert response.status_code == 200