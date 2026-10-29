from pydantic import BaseModel
from transformers import pipeline
from dotenv import load_dotenv
import os
import torch
load_dotenv()
device = os.getenv("ML_RUNTIME_DEVICE", "cpu")
use_fp16 = os.getenv("RUN_ML_FP16") == "True"
precision = torch.bfloat16 if use_fp16 else torch.float32
from utils.logger import get_logger
log = get_logger(__name__) 

try:
    log.info("Loading mDeBERTa-v3")
    zshot = pipeline("zero-shot-classification",
                     model="MoritzLaurer/mDeBERTa-v3-base-mnli-xnli",
                     device=device,
                     torch_dtype=precision)
    log.info(f"Loaded zshot mDeBRETa-v3 in {precision} mode")
except:
    log.error(f"Unable to load mDeBRETa-v3 in {precision}! Exiting!")
    exit()

out_template = ["db_search", "email_search", "code_lookup"]
candidate_labels = [
    "products, computers, electronics, hardware, or shopping",    # DB search
    "contacting an employee or sending an email",                 # Email
    "a product code, part number, or EAN barcode"                 # Ean code
]

# Using mDeBERTa-v3, give it a Hypothesises and a Premise (the prompt) and have it evaulate if the statement is True or False
def get_intent(text, debug=False):
    try:
        log.info("Classifying prompt...")
        output = zshot(text,
                    candidate_labels,
                    multi_label=True,
                    hypothesis_template="This text is about {}.")
        if debug: print(output)
        
        score_map = dict(zip(output["labels"], output["scores"]))
        scores = [score_map[label] for label in candidate_labels]

        if debug: print(scores)
        log.info(f"Labels: {out_template}")
        log.info(f"Classifier confidence: {scores}")
        
        return True, dict(zip(out_template, scores))
    except:
        log.error(f"An exception occurred, cant process intent for: {text}")
        return False, None
#sequence_to_classify = "Chtěl bych vědět jak je na tom moje objednávka, už měla přijít"   
#result = get_intent(sequence_to_classify, True)
#print(result)
