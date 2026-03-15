# Interactive Embeddings Visualization

A production-ready Flask application that converts text inputs into numerical embeddings, reduces them to 2D with PCA, and renders an interactive visualization in the browser. This project is designed as a data science tool for exploring how textual data maps into vector space and for visually analyzing embedding relationships.

---

## Key Features

- **Text embedding** using a pretrained Sentence Transformers model (`all-MiniLM-L6-v2`)
- **Dimensionality reduction** with PCA for 2D visualization
- **Interactive plot** built with Plotly (scatter + optional curve overlay)
- **Modular architecture** (Flask app factory, blueprints, config)
- **Production-ready** (Docker + docker-compose support)

---

## Project Structure

```
InteractiveEmbeddings/
├── backend/
│   ├── requirements.txt
│   ├── wsgi.py
│   └── src/
│       ├── app.py            # Flask app factory and blueprint setup
│       ├── config.py         # Configuration management
│       └── routes.py         # API endpoint (POST /api/visualize)
├── frontend/
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/script.js
│   └── templates/index.html  # Web UI served by Flask
├── docker-compose.yml
├── Dockerfile
├── .env
└── README.md
```

---

## How It Works

1. **Frontend UI** collects multiple text strings and an optional equation to overlay on the plot.
2. **Backend API** accepts the data via `POST /api/visualize`.
3. **Embedding + PCA**:
   - The backend uses Sentence Transformers to convert text into vectors.
   - PCA reduces those vectors to 2D coordinates.
4. **Visualization**: The frontend renders the points as a Plotly scatter chart and optionally overlays the provided equation as a curve.

---

## Running Locally

### 1) Install dependencies

```bash
python -m venv venv
venv\\Scripts\\activate   # Windows
# or: source venv/bin/activate  # macOS/Linux
pip install -r backend/requirements.txt
```

### 2) Run the Flask app

```bash
set FLASK_APP=backend/wsgi.py
set FLASK_ENV=development
python -m flask run
```

Then open: http://127.0.0.1:5000

---

## Running with Docker

```bash
docker-compose up --build
```

Then open: http://localhost:5000

---

## Usage

1. Enter one or more text strings in the vector input fields.
2. Optionally enter an equation (e.g., `y = x**2` or `x**2 + y**2 = 1`).
3. Click **Visualize Vectors** to plot embeddings and overlay the curve.

---

## Example Output

Below is an example of what the visualization can look like when you plot embeddings alongside an equation overlay:

![Example visualization](image.png)

---

## Extension Ideas

- Add more dimensionality reduction options (t-SNE, UMAP)
- Add clustering, nearest-neighbor similarity search, or labeling
- Support larger datasets via async processing and batching

---

## Notes

This project is designed as a data science visualization tool for understanding embedding behavior and exploring vector-space relationships in a production-ready Flask structure."# EmbeddingsTinkerer" 
"# EmbeddingsTinkerer" 
