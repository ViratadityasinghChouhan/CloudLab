from flask import Flask
from config import Config
from db.database import close_db, init_db
from routes.api import api_bp
from routes.pages import pages_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    app.teardown_appcontext(close_db)
    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)

    with app.app_context():
        init_db()

    return app


app = create_app()

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5050))
    app.run(host="127.0.0.1", port=port, debug=True, use_reloader=False)
