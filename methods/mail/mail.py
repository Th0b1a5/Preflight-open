from rapidfuzz import process, fuzz
from utils.gliner import gliner
import warnings
import os
from utils.logger import get_logger
log = get_logger(__name__) 

warnings.filterwarnings("ignore", category=UserWarning)
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

labels = ["person", "name", "jméno", "surname", "příjmení"]
# urchade/gliner_multi-v2.1
# urchade/gliner_small-v2.1

def get_names(text, debug=False):
    # Fetch and get the names from gLiner
    output = []
    entities = gliner.predict_entities(text=text, labels=labels, threshold=0.2)
    
    prev_entity = {'start': -999, 'end': -995, 'text': '', 'label': '', 'score': 0.0}
    for entity in entities:
        combined_text = ""
        # Compute the distance between words and fetch 
        distance = entity['start'] - prev_entity['end']

        if debug: print(f"Found {entity['label']}: {entity['text']} with score {entity['score']}, distance to prev: {distance}")
        
        if distance < 2:
            combined_text = prev_entity['text'] + " " + entity['text']
            del output[-1]
        else:
            combined_text = entity['text']
            prev_entity = entity
            
        output.append(combined_text)
        
    return output

# Uses fuzzy search to compare all the employees
def get_closest_email(in_sentence, employees_dict, debug=False):
    try:
        # Yes we capitalize letters because gLiner for some reason just works better with all capitals (only if the user didnt capitalize it themselves)
        if in_sentence.islower():
            in_formatted = in_sentence.title()
        else:
            in_formatted = in_sentence

        # Run gLiner
        names = get_names(in_formatted, debug)
        if names is None:
            log.warning("gLiner didnt find any names")
            return False, None, 0.0
        log.info(f"gLiner extracted names: {names}")
        if debug: print(names)

        # Compute the closest match from gLiner using fuzzy search
        hiscore = 0.0, ""
        for name in names:
            match = process.extractOne(name, employees_dict.keys(), scorer=fuzz.WRatio)
            
            if match:
                best_match_string, score, _ = match
                if score > hiscore[0]:
                    hiscore = score, best_match_string

        # Format the output and list it out
        if debug: print("---------------------------------------------------------------")
        if debug: print(f"Input: {in_sentence}")
        
        if hiscore[0] > 36:
            if debug: print(f"{employees_dict.get(hiscore[1])} - Confidence: {hiscore[0]}")
            log.info(f"Mail match for: {hiscore[1]} - {hiscore[0]}")
            
            return True, employees_dict.get(hiscore[1]), hiscore[0]
        else:
            if debug: print("NO MATCH")
            if debug: print(f"Closest: {employees_dict.get(hiscore[1])} - Confidence: {hiscore[0]}")
            log.warning(f"No mail match, closest: {hiscore[1]} - {hiscore[0]}")
            
            return False, employees_dict.get(hiscore[1]), hiscore[0]
        # return status (BOOL if it found something), email (STR potential email out), score (FLOAT evaulated confidence)
    except:
        log.error("An exception occurred, mail cant be resolved")
        return False, None, 0.0
    