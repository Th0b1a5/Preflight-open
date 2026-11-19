from qdrant_client import QdrantClient
from qdrant_client.http.exceptions import UnexpectedResponse
from qdrant_client.http.exceptions import ResponseHandlingException
from qdrant_client import models
from concurrent.futures import ThreadPoolExecutor
from FlagEmbedding import BGEM3FlagModel
from utils.gliner import gliner

from utils.logger import get_logger
log = get_logger(__name__) 

from price_parser import parse_price
import json
import math
import time
import threading
import warnings
import re
from collections.abc import Mapping
import numpy as np

from dotenv import load_dotenv
import os
load_dotenv()
device = os.getenv("ML_RUNTIME_DEVICE", "cpu")
use_bf16 = os.getenv("RUN_ML_FP16") == "True"

DENSE_EMBEDDING_SIZE = 1024
embedding_model_lock = threading.Lock()

qdrant_ip = os.getenv("QDRANT_LISTENER")
qdrant_port = os.getenv("QDRANT_PORT")
qdrant_key = os.getenv("QDRANT_KEY")
qdrant_collection = os.getenv("QDRANT_COLLECTION")

name_score_threshold = float(os.getenv("PREFLIGHT_NAME_THRESHOLD"))
desc_score_threshold = float(os.getenv("PREFLIGHT_DESC_THRESHOLD"))

warnings.filterwarnings("ignore", category=UserWarning)
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

try:
    log.info("Loading BGE-m3")
    # FlagEmbedding 1.4.0 natively loads BF16 weights and safely upcasts BF16
    # tensors to FP32 immediately before converting them to NumPy.
    embedding_model = BGEM3FlagModel(
        'BAAI/bge-m3',
        use_fp16=False,
        use_bf16=use_bf16,
        devices=device,
    )
    model_dtype = next(embedding_model.model.parameters()).dtype
    log.info(
        "Loaded BGE-m3: device=%s requested_bf16=%s model_dtype=%s",
        device,
        use_bf16,
        model_dtype,
    )
except Exception as e:
    log.error(
        "Unable to load BGE-m3: error_type=%s requested_bf16=%s device=%s",
        type(e).__name__,
        use_bf16,
        device,
    )
    raise

def get_dtype(value):
    return str(getattr(value, "dtype", type(value).__name__))

def get_qdrant_client():
    # Qdrant likes to kill the connection when unused so we spawn a new one for each request to avoid crashes
    # IP is hardcoded to the rest API 
    return QdrantClient(url=f"http://{qdrant_ip}:6333", api_key=qdrant_key)

def get_dense_sparse(text):
    vector_dense = None
    vector_sparse = None
    try:
        with embedding_model_lock:
            output = embedding_model.encode(
                text,
                return_dense=True,
                return_sparse=True,
            )
        if isinstance(output, Mapping):
            vector_dense = output.get('dense_vecs')
            vector_sparse = output.get('lexical_weights')

        # VALIDATE OUTPUT
        if vector_dense is None or not np.all(np.isfinite(vector_dense)):
            raise ValueError("Dense embedding contains NaN or Inf")
        
    except Exception as e:
        log.error(
            "BGE-m3 encode rejected: error_type=%s error=%s "
            "dense_dtype=%s sparse_dtype=%s",
            type(e).__name__,
            e,
            get_dtype(vector_dense) if vector_dense is not None else "unavailable",
            get_dtype(vector_sparse) if vector_sparse is not None else "unavailable",
        )
        return False, None, None
    return True, vector_dense, vector_sparse

def get_category(vector, qdrant, limit=4, threshold=0.3, followup_threshold = 0.03):
    try:
        result = []
        search_results = qdrant.query_points(
            collection_name="categories",
            query=vector.tolist(),
            limit=limit,
            score_threshold=threshold,
            with_payload=["category"]
        )
        
        first_threshold = 0
        for i, point in enumerate(search_results.points):
            if i == 0:
                first_threshold = point.score
                result.append(point.payload.get("category"))
            else:
                if (first_threshold - followup_threshold) < point.score:
                    result.append(point.payload.get("category"))
            
        log.info(f"Constrained categories: {result}")
        return True, result
    except Exception as e:
        log.error(f"Failed to extract category: {e}")
        return False, None

def extract_price(user_text, debug=False):
    price_labels = ["price", "cena"]
    try:
        entities = gliner.predict_entities(text=user_text, labels=price_labels, threshold=0.4)
        result = []
        if entities is None:
            log.warning("gLiner found no prices")
            return False, None
        
        for entity in entities:
            if debug: print(f"Found {entity['label']}: {entity['text']} with score {entity['score']}")
            # Its legacy regx in case it needs to be changed quickly
            # Just set one True to False
            if True == False:
                price = re.sub(r'[kK]', '000', re.sub(r'[Kk][Čč]', '', entity['text'].replace(' ', '')))
                try:
                    price = int(re.sub(r'[^\d]', '', price))
                    result.append(price)
                except:
                    pass
            else:
                raw = entity['text'].lower()
                # Specificaly treat czech slang
                if "tis" in raw:
                    raw = raw.replace("tisíc", "000").replace("tisic", "000").replace("tis.", "000")
                if "k" in raw and "kč" not in raw:
                    raw = raw.replace("k", "000")
                    
                price = parse_price(raw)
                if price.amount:
                    result.append(int(price.amount))

        if len(result) == 0:
            log.warning(f"gLiner extracted incorrect prices: {entities}")
            return False, result
        
        log.info(f"Extracted price limits: {result}")
        return True, result
    except Exception as e:
        log.error(f"An exception occurred, prices cant be resolved: {e}")
        return False, None
    
def request_qdrant_search(dense, sparse, query_filter, limit):
    qdrant = get_qdrant_client()
    
    try:
        # This is a dual group qdrant query for better precision accuracy. We basicaly let the params and desc vote each other over what they think is the best choice, we also let the names indivdualy fight over each other, then we equaly combine them together for a 50/50 vote split instead of 66.6/33.3
        # This is because the description can sometimes overfight the names with the specs recomending a HP notebook over a MacBook or other way around
        response = qdrant.query_points(
            collection_name=qdrant_collection,
            prefetch=[
                # Group1, names
                models.Prefetch(
                    prefetch=[
                        models.Prefetch(query=dense, using="name_dense", limit=limit, filter=query_filter, score_threshold=name_score_threshold),
                        models.Prefetch(query=sparse, using="name_sparse", limit=limit, filter=query_filter),
                    ],
                    query=models.FusionQuery(fusion=models.Fusion.RRF),
                    limit=limit,
                ),
                # Group2, desc + params
                models.Prefetch(
                    prefetch=[
                        models.Prefetch(query=dense, using="desc_dense", limit=limit, filter=query_filter, score_threshold=desc_score_threshold),
                        models.Prefetch(query=dense, using="params_dense", limit=limit, filter=query_filter, score_threshold=desc_score_threshold),
                        models.Prefetch(query=sparse, using="desc_sparse", limit=limit, filter=query_filter),
                        models.Prefetch(query=sparse, using="params_sparse", limit=limit, filter=query_filter),
                    ],
                    query=models.FusionQuery(fusion=models.Fusion.RRF),
                    limit=limit,
                ),
            ],
            # RFF fusion between the 2 groups
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            limit=limit,
            with_payload=["name", "category", "price", "stock", "product_id", "pro_code"]
            )
        return response

    finally:
        qdrant.close()
    

def get_inventory_by_text(text, limit=3):
    log.info("Vectorized! Querying categories qdrant")
    qdrant = get_qdrant_client()
    
    try:
        with ThreadPoolExecutor(max_workers=3) as executor:
            success = []
            price_process = executor.submit(extract_price, text, debug=False)
            vectorize_process = executor.submit(get_dense_sparse, text)
            
            # 0 - Vectorize
            res, dense, raw_sparse = vectorize_process.result()
            success.append(res)

            if not res:
                log.error("Inventory search stopped: embedding generation failed")
                return False, None
            
            # 1 - Get category from vectorized prompt
            category_process = executor.submit(get_category, dense, qdrant, limit=5)
            res, categories = category_process.result()
            success.append(res)
            # 2 - Get price
            res, prices = price_process.result()
            success.append(res)

        for i, check in enumerate(success):
            if check == False:
                log.warning(f"Inventory method {i} failed")
        
        # Qdrant needs a list, not a dict, 2 lists 1 with the indices (basicaly words but tokenized) and the values of importance itself
        sparse = models.SparseVector(
            indices=[int(indice) for indice in raw_sparse.keys()],
            values=list(raw_sparse.values())
        )
    except Exception as e:
        log.error(f"Failed during input analysis: {e}")
        return False, None
    finally:
        qdrant.close()
          
    try:
        # Construct constraints
        category_filter = []
        price_filter = []
        
        if success[1]:
            category_filter.append(
                models.FieldCondition(
                    key="category",
                    match=models.MatchAny(any=categories)
                )
            )
        
        if success[2]:
            # For 1 select it and give a 15% margin
            if len(prices) == 1:
                target_price = prices[0]
                price_filter.append(
                    models.FieldCondition(
                        key="price",
                        range=models.Range(
                            gte=target_price * 0.85,
                            lte=target_price * 1.15
                        )
                    )
                )
            # For 2 or more we combine min max and apply a 5% margin
            elif len(prices) >= 2:
                min_p, max_p = min(prices), max(prices)
                price_filter.append(
                    models.FieldCondition(
                        key="price",
                        range=models.Range(
                            gte=min_p * 0.95,
                            lte=max_p * 1.05 
                        )
                    )
                )
                
        log.info(f"Querying inventory qdrant")
    except Exception as e:
        log.error(f"Failed during filter construction: {e}")

    try:
        # Request with a hard must filter
        # Must be category and shoudl be price
        query_filter = models.Filter(must=category_filter, should=price_filter)
        response = request_qdrant_search(dense, sparse, query_filter, limit)
        
        # Fall back and remove category constraint
        if response is None or len(response.points) == 0:
            log.warning("Hard constraint failed, setting price as a non requirement")
            query_filter = models.Filter(should=price_filter)
            response = request_qdrant_search(dense, sparse, query_filter, limit)
            
    except UnexpectedResponse as e:
        log.error(f"Qdrant query error: {e}")
        return False, None
    except ResponseHandlingException:
        log.error(f"Qdrant unreachable")
        return False, None
    except Exception as e:
        log.error(f"An exception occurred, falling back to default response: {e}")
        return False, None
    
    result = []
    for point in response.points:
        # Only grab the specific keys, ignoring the rest of the payload bs
        filtered_payload = {
            "name": point.payload.get("name"),
            "category": point.payload.get("category"),
            "price": point.payload.get("price"),
            "stock": point.payload.get("stock"),
            "product_id": point.payload.get("product_id"),
            "pro_code": point.payload.get("pro_code")
        }
        result.append(filtered_payload)
    
    log.info(f"Database result: {result}")
    log.info(f"Database scores: {[(p.payload.get('name')[:30], round(p.score, 4)) for p in response.points]}")
    return True, result
