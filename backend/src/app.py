from flask import Flask, request, jsonify, render_template
from sklearn.decomposition import PCA
from sentence_transformers import SentenceTransformer
import numpy as np
import sympy

from .config import Config
from .routes import api_bp, init_api_blueprint

def create_app():
    app = Flask(__name__,
                static_folder='../../frontend/static',
                template_folder='../../frontend/templates')

    app.config.from_object(Config)

    # Load a pre-trained sentence transformer model
    # This model will be loaded once when the app starts
    try:
        model = SentenceTransformer(app.config['SENTENCE_TRANSFORMER_MODEL'])
    except Exception as e:
        print(f"Error loading SentenceTransformer model: {e}")
        model = None # Handle case where model loading fails

    # Initialize and register blueprints
    init_api_blueprint(model)
    app.register_blueprint(api_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    return app
