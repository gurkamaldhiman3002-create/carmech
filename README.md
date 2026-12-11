# carmech: an AI mechanic grounded in NHTSA data

An agent that diagnoses car problems from a plain-English description, grounded in
official NHTSA recalls and real owner complaints, with safety escalation and measured accuracy.

## Status

- [x] Week 1: NHTSA tools (VIN decode, recalls, complaints), eval set builder, keyword baseline, scorer
- [ ] Week 2: pgvector RAG over complaints, LangGraph agent, safety guardrail, first eval run
- [ ] Week 3: FastAPI + Next.js app, Langfuse tracing, evals in CI, deploy

## Setup (Windows)

```
cd carmech
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

On Mac or Linux use `source .venv/bin/activate` instead.

## Try the live NHTSA tools

```
python -m carmech.lookup --make honda --model civic --year 2015
python -m carmech.lookup --vin YOUR17CHARVIN
```

## Build the eval set

1. Download `COMPLAINTS_RECEIVED_2020-2024.zip` from https://www.nhtsa.gov/nhtsa-datasets-and-apis
2. Unzip it into `data/`
3. Run:

```
python -m carmech.dataset data/COMPLAINTS_RECEIVED_2020-2024.txt --n 2000
python -m carmech.evaluate data/test.jsonl --predictor baseline
```

`dev.jsonl` (200 rows) is for tuning prompts. `test.jsonl` (2,000 rows) is only for final scoring.

## How scoring works

Each complaint is labeled with the vehicle system(s) NHTSA recorded (brakes, engine, steering, ...).

- **top1 / top3:** share of complaints where a true system is the first guess / in the top 3 guesses
- **safety_missed_rate:** of complaints involving a safety-critical system (brakes, steering, air bags,
  fuel, tires, wheels, suspension), the share where no top-3 guess was safety-critical

## Known limits

- Labels are what owners and NHTSA recorded, not a mechanic's confirmed repair.
- Some complaints list several systems. A guess counts as correct if it matches any of them.
- This is not a substitute for a mechanic. Safety-critical symptoms always get a "stop driving" message.

## Results

Keyword baseline on 2,000 held-out complaints: top-1 71.2%, top-3 80.9%, safety-critical cases missed 15.4%.
