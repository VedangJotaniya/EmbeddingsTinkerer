from flask import Blueprint, request, jsonify
from sklearn.decomposition import PCA
from sentence_transformers import SentenceTransformer
import numpy as np
import sympy

# This model will be loaded once when the app starts, passed from create_app
model = None

api_bp = Blueprint("api", __name__, url_prefix="/api")

def init_api_blueprint(app_model):
    global model
    model = app_model

@api_bp.route("/visualize", methods=["POST"])
def visualize():
    data = request.json
    texts_raw = data.get("texts", [])
    equation = data.get("equation", "")

    if not model:
        return jsonify({"error": "Sentence embedding model not loaded. Please check server logs."}), 500

    if not texts_raw:
        return jsonify({"error": "No texts provided for embedding."}), 400

    try:
        # Convert texts to embeddings
        embeddings = model.encode(texts_raw)
        vectors_np = np.array(embeddings)
    except Exception as e:
        return jsonify({"error": f"Error generating embeddings: {str(e)}"}), 500

    n_components = 2 # Visualize in 2D for scatter plot

    if vectors_np.shape[1] < n_components:
        return jsonify({"error": f"Embedding dimensionality ({vectors_np.shape[1]}) is less than target components ({n_components}). Cannot perform reduction."}), 400
    
    curve_points = []
    if equation:
        try:
            x, y = sympy.symbols("x y")
            # Attempt to parse equation in the form y = f(x)
            if "=" in equation:
                lhs, rhs = equation.split("=", 1)
                lhs = lhs.strip()
                rhs = rhs.strip()

                # Handle explicit y = f(x)
                if lhs == "y":
                    expr = sympy.sympify(rhs)
                    x_vals = np.linspace(-5, 5, 100) # Default range
                    y_vals = []
                    for xv in x_vals:
                        try:
                            yv = expr.subs(x, xv)
                            if yv.is_real and np.isfinite(yv):
                                y_vals.append(float(yv))
                            else:
                                y_vals.append(None) # Placeholder for invalid values
                        except Exception:
                            y_vals.append(None) # Handle evaluation errors

                    # Filter out None values and create points
                    valid_points = []
                    for xv, yv in zip(x_vals, y_vals):
                        if yv is not None:
                            valid_points.append({"x": float(xv), "y": yv})
                    curve_points = valid_points
                
                # Handle implicit f(x, y) = 0, specifically for circles x**2 + y**2 = r**2
                elif "x**2" in equation and "y**2" in equation and "=" in equation:
                    try:
                        # Extract r_squared from the equation, assuming it's on the right side
                        # This is a simplified parsing for "x**2 + y**2 = r**2"
                        r_squared_str = rhs.replace("x**2", "").replace("y**2", "").replace("+", "").strip()
                        r_squared = float(r_squared_str)
                        r = np.sqrt(r_squared)

                        x_vals = np.linspace(-r, r, 200) # Generate x values from -r to r
                        
                        for xv in x_vals:
                            try:
                                # Calculate y for both positive and negative square roots
                                y_val_pos = np.sqrt(r_squared - xv**2)
                                y_val_neg = -np.sqrt(r_squared - xv**2)

                                if np.isfinite(y_val_pos):
                                    curve_points.append({"x": float(xv), "y": float(y_val_pos)})
                                if np.isfinite(y_val_neg):
                                    curve_points.append({"x": float(xv), "y": float(y_val_neg)})
                            except Exception:
                                pass # Skip invalid points (e.g., sqrt of negative number)
                        
                        # Sort points by x-value to draw a continuous line
                        curve_points.sort(key=lambda p: p["x"])

                    except (ValueError, sympy.SympifyError, TypeError, NotImplementedError) as e:
                        print(f"Error parsing or evaluating implicit equation \'{equation}\': {e}")
                        curve_points = []

                else:
                    print(f"Unsupported equation format: {equation}")
                    curve_points = []

            else: # If no '=', assume it's an explicit function of x, e.g., "x**2"
                expr = sympy.sympify(equation)
                x_vals = np.linspace(-5, 5, 100) # Default range
                y_vals = []
                for xv in x_vals:
                    try:
                        yv = expr.subs(x, xv)
                        if yv.is_real and np.isfinite(yv):
                            y_vals.append(float(yv))
                        else:
                            y_vals.append(None)
                    except Exception:
                        y_vals.append(None)

                valid_points = []
                for xv, yv in zip(x_vals, y_vals):
                    if yv is not None:
                        valid_points.append({"x": float(xv), "y": yv})
                curve_points = valid_points

        except (sympy.SympifyError, TypeError, ValueError, NotImplementedError) as e:
            print(f"Error parsing or evaluating equation \'{equation}\': {e}")
            curve_points = [] # Ensure curve_points is empty if there\'s an error

    try:
        # Use PCA for dimensionality reduction
        pca = PCA(n_components=n_components)
        reduced_vectors = pca.fit_transform(vectors_np).tolist()
    except Exception as e:
        return jsonify({"error": f"Error during dimensionality reduction: {str(e)}"}), 500

    print(f"Generated curve points: {curve_points}") # Debugging line
    # Return reduced vectors along with original texts for labeling and curve points
    return jsonify({"reduced_vectors": reduced_vectors, "labels": texts_raw, "curve_points": curve_points})
