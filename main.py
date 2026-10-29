from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
import utils.schemas as schm
from utils.logger import get_logger
log = get_logger(__name__) 
from fastapi.middleware.cors import CORSMiddleware
from concurrent.futures import ThreadPoolExecutor
from prometheus_fastapi_instrumentator import Instrumentator

from methods.mail.mail import get_closest_email
from methods.ean.ean_code import extract_ean
from methods.inventory.vector_db import get_inventory_by_text
from methods.inventory.vector_db import get_dense_sparse
from intent_classifier.classifier import get_intent

import time
import os

employees_path = os.getenv("EMPLOYEES_CSV_PATH")
port = int(os.getenv("PREFLIGHT_PORT"))
interface = os.getenv("PREFLIGHT_LISTEN_INTERFACE")
threshold = float(os.getenv("PREFLIGHT_PATH_SELECTION_THRESHOLD"))

app = FastAPI()
# Prometheus expose to /metrics, just basic http request stuff
Instrumentator().instrument(app).expose(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins (good for testing, lock down in production!)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

employees = {}
with open(employees_path, "r") as file:
    for i, line in enumerate(file):
        if i != 0:
            line = line.strip()
            name, email = line.split(",")
            employees[name] = email
names_list = list(employees.keys())


@app.get("/health")
def alive_check(request: Request):
    return {"status": "Online"}
        
# Full version, implemented paralell execution
@app.post("/preflight")
def get_paralell_preflight(user_in: schm.Input, request: Request, bg_tasks: BackgroundTasks):
    prompt = user_in.prompt
    log.info(f"User prompt: {prompt}")
    
    # We execute everything but just leave out what isnt classified, yes it takes up bandwidth and computing but is quicker by about 300ms, since its also so quick it shoudlnt throttle due to the influx of users, because everyone gets processed immidiately
    with ThreadPoolExecutor(max_workers=4) as executor:
        intent_process = executor.submit(get_intent, prompt, debug=False)
        products_process = executor.submit(get_inventory_by_text, prompt, limit=user_in.product_limit)
        email_process = executor.submit(get_closest_email, prompt, employees)
        ean_process = executor.submit(extract_ean, prompt)

        success = []
        # 0
        res, intent_scores = intent_process.result()
        success.append(res)
        
        # 1
        res, products = products_process.result() 
        success.append(res)
        # 2
        res, email, email_score = email_process.result()
        success.append(res)
        # 3
        res, ean_codes = ean_process.result()
        success.append(res)
    
    if success[0] == False:
        intent_scores = {"db_search": 1, "email_search": 1, "code_lookup": 1}
        log.error("Classifier failed, falling back to enabling every method.")
        
    for i, check in enumerate(success):
        if check == False:
            log.warning(f"Method {i} failed")
    
    if intent_scores["db_search"] > threshold:
        pass
    else:
        products = None
        
    if intent_scores["email_search"] > threshold:
        email = {email: email_score}
    else:
        email = None
        
    if intent_scores["code_lookup"] > threshold:
        pass
    else:
        ean_codes = None
    
    result = {"intent_scores": intent_scores,
                "inventory_search": products,
                "email_search": email,
                "ean_codes": ean_codes}
    
    return result 

# These are for a friend who doesnt like change, its a port of a seperate small python script that my friend vibecoded, dont question it
@app.post("/embed_dense")
def dense(user_in: schm.EmbedInput):
    # Grab the text from your Pydantic schema
    text_input = user_in.inputs if getattr(user_in, 'inputs', None) else user_in.input
    if not text_input:
        raise HTTPException(204)
    log.info(f"Embedding dense for input: {text_input}")
    if isinstance(text_input, str):
        text_input = [text_input]

    # Run it through your existing BGEM3 model in vector_db!
    success, dense_vecs, _ = get_dense_sparse(text_input)
    # Format it perfectly to match the friend's API
    data = [{"embedding": d.tolist()} for d in dense_vecs]
    return {"data": data}

@app.post("/embed_sparse")
def sparse(user_in: schm.EmbedInput):
    text_input = user_in.inputs if getattr(user_in, 'inputs', None) else user_in.input
    if not text_input:
        raise HTTPException(204)
    log.info(f"Embedding sparse for input: {text_input}")
    if isinstance(text_input, str):
        text_input = [text_input]

    # Run it through your existing model
    success, _, sparse_vecs = get_dense_sparse(text_input)
    
    res = []
    # sparse_vecs is a list of dictionaries (one for each input string)
    for lw in sparse_vecs:
        indices = []
        values = []
        for word_str, weight in lw.items():
            try:
                # The tokens are usually already numeric strings
                indices.append(int(word_str))
                values.append(float(weight))
            except ValueError:
                pass # Skip any weird unknown tokens

        res.append({"indices": indices, "values": values})

    return res
    
if __name__ == "__main__":
    import uvicorn
    #is_container = os.path.exists("/.dockerenv")
    log.info("v1.2.0")
    uvicorn.run(app, host=interface, port=port)
    