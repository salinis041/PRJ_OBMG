from flask import Flask, jsonify

from data_proxy.auth.oauth import oauth_api
from data_proxy.api.v1.provider_routes import provider_api


def create_app():

    app = Flask(__name__)

    app.register_blueprint(oauth_api)
    app.register_blueprint(provider_api)

    @app.route("/health")
    def health():
        return jsonify({
            "status": "success",
            "service": "data-proxy"
        })

    return app