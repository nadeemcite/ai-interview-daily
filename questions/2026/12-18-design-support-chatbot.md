---
day: 4
date: "2026-12-18"
topic_id: design-support-chatbot
bucket: LLM system design
subtopic: "Design a customer-support chatbot at scale"
difficulty: hard
status: missed
---

## Sawaal

Ek badi e-commerce company tumse kehti hai: "Hamare liye ek customer-support chatbot design karo jo roz lakhon users ko handle kare. Users order status, returns, refunds aur product ke baare me poochhenge." Tum is system ko high level pe kaise design karoge: request ka flow kya hoga, jawab ke liye knowledge kahan se aayegi, kab LLM use hoga aur kab simple deterministic logic, human agent ko kab handover hoga, aur scale, latency, cost, safety aur quality ko kaise sambhaloge?

## Hint

Socho ki har sawaal ko seedha LLM tak bhejne ki zaroorat nahi hai: pehle intent samjho, phir sahi source chuno (live system/API, documents ka RAG, ya insaan), aur ye bhi ki galat jawab ya galat action user ko kitna nuksaan de sakta hai.

## Model answer

- **Requirements pehle clear karo:** kaunse use cases (order status, returns, FAQs), traffic (lakhon/din, peak), latency target (kuch seconds), languages (Hinglish/English), aur kaunse actions bot khud kar sakta hai aur kaunse nahi (jaise refund).
- **Entry layer:** API gateway + auth (user logged-in hai ya nahi), rate limiting, aur session/conversation store taaki multi-turn context rahe.
- **Guardrails pehle:** input pe PII masking, prompt-injection aur abuse checks. Customer tickets me users anjaane me sensitive data daal dete hain, isliye PII handling non-negotiable hai.
- **Intent routing:** ek chhota/sasta classifier ya chhota LLM sawaal ko route karta hai: transactional (order status, return start), knowledge (policy, product info), chit-chat, ya out-of-scope.
- **Transactional sawaal:** LLM ko guess nahi karne do. Tool/API calls se order system ya CRM se live data lao, aur LLM sirf us data ko friendly jawab me badle. Actions (return initiate) ke liye confirmation aur business rules lagao.
- **Knowledge sawaal:** RAG. Help-center articles aur policies ko chunk karke embeddings banao, hybrid search (keyword + vector) + reranking, phir LLM ko sirf retrieved context ke saath jawab dene do, citations ke saath. Context me jawab na ho to "mujhe nahi pata" bole.
- **Human handover:** jab confidence kam ho, user baar-baar gussa dikhaye ya "agent se baat" maange, sensitive/complaint cases hon, ya tool fail ho. Handover me conversation summary agent ko do.
- **Scale aur latency:** stateless services, horizontal scaling, queues for spikes. Streaming responses taaki user ko pehla token jaldi dikhe. Caching: FAQ answers aur prompt/prefix caching. Simple sawaalon ke liye chhota model, mushkil ke liye bada (model routing).
- **Cost:** har request ko bade model pe mat bhejo; routing, caching, chhote prompts, aur retrieved context ko top-k tak limit karo.
- **Reliability:** LLM provider timeout/429 pe retries with backoff, fallback model, aur worst case me "hum aapko agent se jod rahe hain".
- **Observability aur quality:** har conversation ka trace (intent, retrieved docs, tool calls, latency, cost), offline golden-dataset evals har change pe, online metrics jaise resolution rate, handover rate, CSAT, thumbs up/down, aur feedback loop se failures ko eval set me add karna.
- **Safety:** output guardrails (koi galat promise ya policy ke khilaaf baat nahi), aur LLM ko seedha sensitive action ka authority mat do; action layer rules enforce kare.

## Analogy

Bade hospital ka reception desk: pehle ek receptionist poochhta hai ki dikkat kya hai. Agar sirf report chahiye to computer se nikaal deta hai (live data/API). Agar general jaankari chahiye to notice board ya guide book dikhata hai (RAG). Aur agar case serious ya confusing hai to doctor ke paas bhej deta hai (human handover). Har patient ko seedha senior doctor ke paas bhejna na zaroori hai, na sasta.

## Diagram

```mermaid
flowchart LR
    U[User] --> G[API gateway: auth, rate limit]
    G --> P[Input guardrails: PII mask, injection check]
    P --> I{Intent router}
    I -- Transactional --> T[Tools / APIs: orders, returns, CRM]
    I -- Knowledge --> R[RAG: hybrid search + rerank]
    R --> KB[(Help center / policy docs)]
    I -- Out of scope / low confidence --> H[Human agent + summary]
    T --> L[LLM: jawab banao]
    R --> L
    L --> O[Output guardrails]
    O --> U
    L -. low confidence / angry user .-> H
    G -.-> S[(Session store)]
    L -.-> OB[Observability: traces, cost, feedback]
```

## Code

```python
# Toy support-chatbot router: intent -> source of truth (stdlib only)

orders = {"4521": {"status": "delivered", "days_ago": 3}}
policies = {
    "return": "Items can be returned within 7 days of delivery.",
    "refund": "Refunds are processed within 5-7 business days after the return is received.",
}


def route_intent(msg):
    m = msg.lower()
    if "agent" in m or "human" in m or "complaint" in m:
        return "human"
    if "order" in m and ("where" in m or "status" in m or "kahan" in m):
        return "order_status"
    if any(k in m for k in ("return", "refund", "policy")):
        return "policy"
    return "unknown"


def handle(msg, user_orders=None):
    intent = route_intent(msg)
    if intent == "human":
        return intent, "Connecting you to a human agent with your chat summary."
    if intent == "order_status":
        for oid, o in orders.items():
            if oid in msg:
                return intent, f"Order {oid} is {o['status']} ({o['days_ago']} days ago)."
        return intent, "Please share your order number."
    if intent == "policy":
        key = "refund" if "refund" in msg.lower() else "return"
        return intent, policies[key]  # in real life: RAG over docs, LLM phrases the answer
    return intent, "I am not sure. Should I connect you to an agent?"


tests = [
    "Where is my order 4521?",
    "What is your return policy?",
    "When will I get my refund?",
    "I want to talk to an agent",
    "Do you sell umbrellas?",
]
for msg in tests:
    intent, reply = handle(msg)
    print(f"[{intent:12}] {msg!r} -> {reply}")
```

## Interview me kaise bolein

Main pehle requirements clear karunga: use cases, traffic, latency aur languages, phir ek router rakhunga jo har sawaal ko transactional, knowledge ya human handover me bhejta hai.
Transactional sawaalon ka jawab live APIs se aata hai aur knowledge sawaalon ka RAG se, taaki LLM sirf data ko samjha kar bole, guess na kare; scale ke liye caching, chhota-model routing aur streaming use karunga.
Production me main har conversation trace karunga, resolution rate aur handover rate track karunga, aur PII masking aur output guardrails shuru se design ka hissa rahenge.

## Nadeem ka jawab

_pending_

## Feedback

_pending_
