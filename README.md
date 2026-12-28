# Preflight

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Qdrant](https://img.shields.io/badge/Qdrant-DC2626?style=flat-square&logo=qdrant&logoColor=white)](https://qdrant.tech/)
[![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)](Dockerfile)
[![License: MITNC-1.1](https://img.shields.io/badge/License-MITNC--1.1-red.svg?style=flat-square)](LICENSE)

Preflight system for AI chatbot, preloads as much information into the context window as possible.

# Parallel preloading

Preflight uses a intent classification neural network based on **mDeBERTa-v3**, with that it can based on the input categorize the input into 3 groups, each group can be selected independently so a request can turn out to be classified as all 3 groups or none. To keep the speed quick and the paralelization true we start all the processes, classifier, Inventory search, Email extraction and Tracking ID extraction at the same time in paralell. Utilizes Python and FastAPI.

![](assets/preflight_schema.png)

## Inventory search

It takes out all possible categories from our database, vectorize them and put it in a new collection. When a request comes we first pass the prompt through it, get the categories with the best match and constraint them in the search itself.
Using a small **BAAI/bge-m3**, it can search insanely quicky through thousands of items and can understand meaning instead of keywords. We also use a sparse and dense split architecture to get the highest accuracy, we also have 6 total layers in **QDRANT**, 3 classes (vectorized name, vectorized description, vectorized specifications) x2 accounting for sparse and dense layers each. After we vectorize the input and get a constraint from NuExtract, we feed that into our 6 layered QDRANT db which returns the top 3 or 5 closest items in our database.

## EAN and ID codes lookup

Using a brand new transformer network called **gLiner** we are able to extract the id from the prompt based on the meaning of the words around it, avoiding the issue that regex has, it doesnt get confused by the price or other numbers since its context based. gLiner also has an added benefit of no hallucination, since it isnt a generative model and instead "picks" the word out of the sentence it isnt prone to hallucinating a slightly diffrent code, unlike casualy LLMs. Though not 100% proof to mistakes.

## Email search

Also uses the same gLiner model. To combat spelling mistakes we also use a **gLiner** model. gLiner tries to extract any names or surnames out of the text, then we take a big dictionary of names and emails attached to them, and perform a **fuzzy search** on them, and fetch the last 3 emails from the user with the higest score.
(Issue: The user may ask for the last email, or emails from yesterday, this will either completly fail leaving the LLM to handle it or worse fetch something completly else)
(doesnt fetch any emails yet)

# Summary

1. The neural network decides what intents or types of stuff are useful for the prompt.
2. Some/all/none of the 3 options run in paralell preloading as much as possible.
3. Formats it in a single prompt attached to the original message.

Just to be clear, this isnt a router telling an LLM what it has access to, or editing the prompt, this goes before a single LLM touches the prompt and tries to give it as much context as possible so that the LLM doesnt waste time manualy searching for all the data it needs.
This is especialy apparent and effective for larger models, for slow running hardware or during peak usage.
The speed is pretty good compared to LLMs, especialy big ones or on CPUs.

## Benchmarks:

### CPUs:
 - Intel Ultra 7 285v - 1.2s
 - Old Intel Xeon (2015 ish) - 4s
 - Ryzen 9 9900X3D - 400ms

### GPUs:
 - GTX 1660 6Gb - To be tested
 - RTX 5090 32Gb - 120ms
 
Im aware that the speed is mainly affected my memory bandwidth but this is all i can get. 
Im also aware that the speed relies heavily on the qdrant server latency, all of the tests (except the xeon) had qdrant either on LAN or directly on device.
In FP16 mode takes roughly 3.5Gb of RAM/VRAM.

# Usage

Run the default docker compose file for CPU inference

```
docker compose up
```
For other GPU vendors (like AMD or Intel) use specific docker compose commands

**Nvidia:**
```
docker compose -f docker-compose-cuda.yml up
```

**AMD:**
```
docker compose -f docker-compose-rocm.yml up
```

**Intel:**
```
docker compose -f docker-compose-xpu.yml up
```

# Notes
Nearly all the code was written by hand by me, tests, nuextract tests, unfinished intent classifier, and unused scripts were LLM generated. Core is hand made.

Added a little vibecoded interface for testing 
UI with: python3 -m http.server 8080 

Sorted by Most important -> Least important

- [ ] Fix the evaulation model for intent to stop evaulating ean search as 100%
- [ ] NEED to implement tests
- [ ] Add lifespan instead of standart import
- [x] Add err handling
- [x] Need to actualy implement paralel paths
- [x] Ean codes only return the code, need to search and retrive the product itself
- [x] (in progress) gLiner price exstract in vector_db currently returns only top price, need to return all (func extract_price)
- [x] Implement GPU support
- [x] Add grafana
- [x] NEED to only load gliner once, currently loads in mail
- [x] Tracking id is kinda broken with returning False results, wont return false even if no IDs are found