---
day: 3
date: "2026-12-17"
topic_id: eval-golden-dataset
bucket: Evals and LLM-as-judge
subtopic: "Building a golden dataset"
difficulty: easy
status: missed
---

## Sawaal

Tumne ek RAG chatbot banaya hai jo HR policy documents pe sawaalon ka jawab deta hai. Har prompt change ke baad tum kaise pakka karoge ki jawab pehle se behtar hue ya kharab? Iske liye ek "golden dataset" kaise banaoge: usme kya-kya hoga, examples kahan se loge, kitne chahiye, aur usse kaise evaluate karoge?

## Hint

Socho ki har baar kisi insaan se poochhe bina "sahi jawab kya hona chahiye tha" ka reference kaise rakha jaaye, aur wo reference sirf aasaan sawaalon tak hi seemit na ho.

## Model answer

- **Golden dataset kya hai:** ek curated set of (input, expected output) pairs, jahan expected output ek trusted reference hota hai, aksar human-verified. Har change ke baad system ko isi fixed set pe chalakar scores compare karte hain, taaki "pehle vs ab" fair comparison ho.
- **Ek example me kya hota hai:** sawaal, expected answer ya key facts, aur RAG me expected source chunk/document (retrieval check ke liye). Saath me metadata: category, difficulty, language.
- **Examples kahan se:** sabse achha source real user queries / production logs hain (PII hata kar). Iske saath domain experts ke likhe sawaal, aur kuch synthetic sawaal jo gaps bharein. Sirf synthetic data real usage se alag ho sakta hai.
- **Coverage:** sirf easy "happy path" nahi. Edge cases, ambiguous sawaal, multi-document sawaal, aur "jawab document me hai hi nahi" wale sawaal bhi rakho, taaki hallucination aur refusal behaviour test ho.
- **Kitne:** koi fixed number nahi. Shuru me 50–100 achhe, diverse examples kaafi hote hain, phir production failures ko dataset me add karte raho. Quality aur diversity, quantity se zyada matter karti hai.
- **Kaise evaluate karein:** retrieval metrics (jaise recall@k, expected chunk aaya ya nahi), answer metrics (exact match kam hi kaam aata hai, isliye semantic similarity ya LLM-as-judge rubric), aur human spot-checks. Scores ko version ke saath track karo.
- **Maintenance:** dataset ko version karo (git), prompt ya model ke saath leak na hone do, aur jab documents/policies badlein to expected answers update karo.

## Analogy

School ka question paper aur answer key: teacher har exam me wahi fixed paper aur answer key use karta hai, taaki pata chale student ki taiyaari sudhri ya bigdi. Agar har baar naya paper ho, to comparison fair nahi hoga. Aur paper me sirf aasaan sawaal hon to asli kamzori kabhi pakdi nahi jaayegi.

## Diagram

```mermaid
flowchart LR
    L[Production logs / user queries] --> C[Curate: PII hatao, dedupe]
    E[Domain expert sawaal] --> C
    X[Edge cases + no-answer sawaal] --> C
    C --> H[Human verify expected answers + source chunks]
    H --> G[(Golden dataset, versioned)]
    G --> R[Naya prompt / model chalao]
    R --> M[Score: retrieval + answer metrics]
    M --> D{Pehle se behtar?}
    D -- Haan --> S[Change ship karo]
    D -- Nahi --> F[Regression analyse karo]
    F -. naye failures add karo .-> G
```

## Code

```python
# Tiny golden-dataset eval for a toy RAG answerer (stdlib only)

golden = [
    {"q": "Annual leave kitni milti hai?", "expected_doc": "leave-policy", "key_facts": ["18 days"]},
    {"q": "Work from home kitne din allowed hai?", "expected_doc": "wfh-policy", "key_facts": ["2 days"]},
    {"q": "Company ka CEO kaun hai?", "expected_doc": None, "key_facts": ["not found"]},  # no-answer case
]

docs = {
    "leave-policy": "Employees get 18 days of annual leave per year.",
    "wfh-policy": "Employees may work from home 2 days per week.",
}

def retrieve(q):
    ql = q.lower()
    if "leave" in ql:
        return "leave-policy"
    if "work from home" in ql:
        return "wfh-policy"
    return None

def answer(q):
    doc = retrieve(q)
    if doc is None:
        return None, "Sorry, not found in the policy documents."
    return doc, docs[doc]

retrieval_hits = answer_hits = 0
for ex in golden:
    doc, ans = answer(ex["q"])
    r_ok = doc == ex["expected_doc"]
    a_ok = all(k.lower() in ans.lower() for k in ex["key_facts"])
    retrieval_hits += r_ok
    answer_hits += a_ok
    print(f"{'PASS' if r_ok and a_ok else 'FAIL'}  {ex['q']}  -> {ans}")

n = len(golden)
print(f"retrieval accuracy: {retrieval_hits / n:.0%}")
print(f"answer accuracy:    {answer_hits / n:.0%}")
```

## Interview me kaise bolein

Golden dataset ek curated, human-verified set of sawaal aur unke expected jawab hota hai, jis pe har prompt ya model change ke baad system ko test karke pehle se compare karte hain.
Main ise zyada tar real user queries se banata hoon, PII hata kar, aur usme edge cases aur "jawab nahi hai" wale sawaal bhi daalta hoon, taaki sirf aasaan cases na test hon.
Evaluate karte waqt retrieval aur answer dono alag se score karta hoon, dataset ko version karta hoon, aur production me jo failures aate hain unhe wapas dataset me add karta rehta hoon.

## Nadeem ka jawab

_pending_

## Feedback

_pending_
