# Demonstrates: an app-factory app with custom 404/500 error pages and
# logging — the "system under test" for test_app.py in this folder.
# Run app:   python app.py      (debug is OFF so the custom 500 page shows;
#                                visit /missing and /boom to see the pages)
# Run tests: pytest -v
import logging

from flask import Flask, abort, render_template_string, request

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def create_app(config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev"
    if config:
        app.config.update(config)

    @app.route("/")
    def index():
        app.logger.info("home page requested by %s", request.remote_addr)
        return "<h1>Welcome</h1><p>Try /greet?name=Ada, /missing, or /boom.</p>"

    @app.route("/greet")
    def greet():
        name = request.args.get("name", "").strip()
        if not name:
            return "<p>name is required</p>", 400
        return f"<h1>Hello, {name}!</h1>"

    @app.route("/boom")
    def boom():
        raise RuntimeError("simulated failure")   # exercises the 500 handler

    @app.errorhandler(404)
    def page_not_found(e):
        # Returning the status code explicitly is essential — without it,
        # this "not found" page would be served as a 200.
        return render_template_string(
            "<h1>404 — nothing here</h1><p>No route matches <code>{{ path }}</code>.</p>",
            path=request.path,
        ), 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.error("unhandled error on %s", request.path, exc_info=True)
        return "<h1>500 — something broke</h1><p>It's logged. Sorry!</p>", 500

    return app


# abort(404) anywhere in a view also routes through the 404 handler:
# task = find_task(id) or abort(404)


if __name__ == "__main__":
    # debug=False on purpose: with debug on, the interactive debugger replaces
    # the custom 500 page.
    create_app().run(debug=False)
