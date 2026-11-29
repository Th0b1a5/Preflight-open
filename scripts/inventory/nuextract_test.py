import json
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import time

def predict_NuExtract(model, tokenizer, texts, template, batch_size=1, max_length=10_000, max_new_tokens=4_000):
    template = json.dumps(json.loads(template), indent=4)
    prompts = [f"""<|input|>\n### Template:\n{template}\n### Text:\n{text}\n\n<|output|>""" for text in texts]
    
    outputs = []
    with torch.no_grad():
        for i in range(0, len(prompts), batch_size):
            batch_prompts = prompts[i:i+batch_size]
            batch_encodings = tokenizer(batch_prompts, return_tensors="pt", truncation=True, padding=True, max_length=max_length).to(model.device)

            pred_ids = model.generate(**batch_encodings, max_new_tokens=max_new_tokens)
            outputs += tokenizer.batch_decode(pred_ids, skip_special_tokens=True)

    return [output.split("<|output|>")[1] for output in outputs]

model_name = "numind/NuExtract-1.5-smol"
device = "cpu"
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.bfloat16, trust_remote_code=True).to(device).eval()
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)

text = """Mame ten novy HP Omnibook flip ultra intel? do 35k. a taky jestli uz mame ten novy M5 macbook air, nejlepe za 48k"""

template = """{
    "products": [
        {
            "manufacturer": "",
            "product_name": "",
            "price": ""
        }
    ]
}"""

start_time = time.perf_counter()
prediction = predict_NuExtract(model, tokenizer, [text], template)[0]

end_time = time.perf_counter()
execution_time_ms = (end_time - start_time) * 1000
print(prediction)
print(f"Execution time: {execution_time_ms:.2f} ms")