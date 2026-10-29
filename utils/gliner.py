from gliner import GLiNER
from utils.logger import get_logger
from dotenv import load_dotenv
import os

load_dotenv()
device = os.getenv("ML_RUNTIME_DEVICE", "cpu")
use_fp16 = os.getenv("RUN_ML_FP16") == "True"

log = get_logger(__name__) 

try:
    log.info("Loading gLiner")
    if use_fp16:
        gliner = GLiNER.from_pretrained("urchade/gliner_multi-v2.1", local_files_only=False).to(device).bfloat16()
    else:
        gliner = GLiNER.from_pretrained("urchade/gliner_multi-v2.1", local_files_only=False).to(device)
    log.info(f"Loaded gLiner in {use_fp16} (use bfloat16) mode")
except:
    log.error(f"Unable to load gLiner in {use_fp16} (use bfloat16)! Exiting!")
    exit()
    