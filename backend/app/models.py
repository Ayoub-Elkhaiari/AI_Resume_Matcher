# app/models.py
from sentence_transformers import SentenceTransformer

# Load the model once at startup
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)
