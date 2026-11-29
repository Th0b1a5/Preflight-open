from qdrant_client import QdrantClient
from qdrant_client import models
from FlagEmbedding import BGEM3FlagModel
import json

from dotenv import load_dotenv
import os

load_dotenv()
qdrant_ip = os.getenv("QDRANT_LISTENER")
qdrant_port = os.getenv("QDRANT_PORT")

embedding_model = BGEM3FlagModel('BAAI/bge-m3', use_fp16=True)
qdrant = QdrantClient(url=f"http://{qdrant_ip}:{qdrant_port}")

def get_desne(text):
    output = embedding_model.encode(text, return_dense=True, return_sparse=False)
    vector_dense = output['dense_vecs']
    
    return vector_dense

qdrant.recreate_collection(
    "categories",
    vectors_config=models.VectorParams(
        size=1024,
        distance=models.Distance.COSINE,
    )
)

points = []
with open("methods/inventory/inventory/enriched_categories.json", "r", encoding="utf-8") as file:
    categories = json.load(file)
    
for idx, (name, desc) in enumerate(categories.items()):
    category_to_vect = f"{name}: {desc}"
    print(category_to_vect)
    # 1. Get your dense vector from your helper function
    vector_dense = get_desne(category_to_vect)
    point = models.PointStruct(
        id=idx,
        vector=vector_dense.tolist(),
        payload={"category": name,
                 "description": desc}
        )
    points.append(point)

# 3. Upload them all at once! (Batching is much faster than doing it one by one)
qdrant.upsert(
    collection_name="categories",
    points=points
)
print("Successfully uploaded to Qdrant!")
