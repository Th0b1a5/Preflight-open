import warnings
import os
from utils.gliner import gliner
from utils.logger import get_logger
from qdrant_client import models
from qdrant_client import QdrantClient

from dotenv import load_dotenv
import os
load_dotenv()
qdrant_ip = os.getenv("QDRANT_LISTENER")
qdrant_port = os.getenv("QDRANT_PORT")
qdrant_key = os.getenv("QDRANT_KEY")
qdrant_collection = os.getenv("QDRANT_COLLECTION")

def get_qdrant_client():
    # Qdrant likes to kill the connection when unused so we spawn a new one for each request to avoid crashes
    return QdrantClient(url=f"http://{qdrant_ip}:6333", api_key=qdrant_key)
log = get_logger(__name__) 

warnings.filterwarnings("ignore", category=UserWarning)
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

labels = ["code", "ean", "ID"]

def get_prod_from_code(target_codes):
    qdrant = get_qdrant_client()

    log.info("Querying qdrant for IDs and codes")
    
    # Since product_id is always an int, pro_code is always a str but looks like a int and ean is always a str, we need to handle them separately.
    # This converts the avatible to int and feeds it to just product_id, the strings are fed to the others
    target_codes_int = [int(code) for code in target_codes if code.isdigit()]

    query_filter = models.Filter(
    should=[
        models.FieldCondition(
            key="product_id",
            match=models.MatchAny(any=target_codes_int)
        ),
        models.FieldCondition(
            key="pro_code",
            match=models.MatchAny(any=target_codes)
        ),
        models.FieldCondition(
            key="ean",
            match=models.MatchAny(any=target_codes)
        )
    ]
    )
    try:
        response = qdrant.query_points(
            collection_name=qdrant_collection,
            query_filter=query_filter,
            limit=len(target_codes), # Ensure the limit is high enough to return all matches
            with_payload=["name", "category", "price", "stock", "product_id", "pro_code"]
        )
    except Exception as e:
        log.error(f"Failed to query qdrant for products: {e}")
        qdrant.close()
        return []
    
    try:
        result = []
        for point in response.points:
            # Only grab the specific keys, ignoring the rest of the payload junk
            filtered_payload = {
                "name": point.payload.get("name"),
                "category": point.payload.get("category"),
                "price": point.payload.get("price"),
                "stock": point.payload.get("stock"),
                "product_id": point.payload.get("product_id"),
                "pro_code": point.payload.get("pro_code")
            }
            result.append(filtered_payload)
    except:
        log.error("Failed to process qdrant response")
        qdrant.close()
        return []
        
    log.info(f"Database result: {result}")
    qdrant.close()
    return result

def extract_ean(user_text, debug=False):
    try:
        entities = gliner.predict_entities(text=user_text, labels=labels, threshold=0.42)
        result = []
        if entities is None:
            log.warning("gLiner found no codes")
            return False, None
        
        for entity in entities:
            if debug: print(f"Found {entity['label']}: {entity['text']} with score {entity['score']}")
            result.append(entity['text'])
            
        if len(result) == 0:
            return False, result
            
        log.info(f"gLiner found codes: {result}")
        try:
            result = get_prod_from_code(result)
        except Exception as e:
            log.error(f"Failed to query qdrant for products: {e}")
            return False, None
            
        if len(result) == 0:
            return False, None
            
        return True, result
    except Exception as e:
        log.error(f"An exception occurred, ean codes cant be resolved: {e}")
        return False, None