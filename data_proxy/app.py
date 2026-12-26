from flask import Flask, jsonify

from data_proxy.auth.oauth import oauth_api
from data_proxy.api.v1.provider_routes import provider_api
from data_proxy.api.v1.added_details_routes import added_details_api
from data_proxy.api.v1.task_routes import task_api
from data_proxy.api.v1.care_team_routes import care_team_api
from data_proxy.api.v1.overview_routes import overview_api


def create_app():

    app = Flask(__name__)

    app.register_blueprint(oauth_api)
    app.register_blueprint(provider_api)
    app.register_blueprint(added_details_api)
    app.register_blueprint(task_api)
    app.register_blueprint(care_team_api)
    app.register_blueprint(overview_api)

    @app.route("/health")
    def health():
        return jsonify({
            "status": "success",
            "service": "data-proxy"
        })

    return app