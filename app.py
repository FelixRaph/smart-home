from flask import Flask, render_template

from modules.todos import todos_bp
from modules.settings import settings_bp
from modules.weather import weather_bp
from modules.groceries import groceries_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY="",
        DEBUG=False,
        TESTING=False,
    )

    if test_config:
        app.config.update(test_config)

    app.register_blueprint(weather_bp)
    app.register_blueprint(todos_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(groceries_bp)

    @app.get("/")
    def index():
        return render_template("index.html")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
