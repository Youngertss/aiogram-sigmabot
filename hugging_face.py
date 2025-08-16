# import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from detoxify import Detoxify

async def is_sigma_tox(text):
    
    results = Detoxify('original').predict(text)


    # print(text)
    print(results)
    if results["toxicity"] > 0.06 or results["severe_toxicity"] > 0.6:
        return False
    return True
    

# {'toxicity': 0.0010357501, 'severe_toxicity': 0.00010430082, 'obscene': 0.00018088592, 'threat': 0.000116135314, 
# 'insult': 0.00017972323, 'identity_attack': 0.00015449076}




