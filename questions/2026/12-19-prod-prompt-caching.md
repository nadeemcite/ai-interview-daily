---
day: 5
date: "2026-12-19"
topic_id: prod-prompt-caching
bucket: Production gotchas
subtopic: "Prompt caching: what to cache and why"
difficulty: medium
status: asked
---

## Sawaal

Tumhara RAG chatbot har request pe lagbhag 6,000 tokens ka input bhejta hai: ek lamba system prompt, tool definitions, retrieved documents aur user ka sawaal. Bill aur time-to-first-token dono zyada hain, aur team prompt caching lagane ki soch rahi hai. Prompt caching kya hai, isme exactly kya cache hota hai (aur kya nahi), prompt ko kaise arrange karoge taaki cache zyada se zyada hit ho, kaunsi galtiyan cache tod deti hain, aur kaise pata karoge ki caching se sach me fayda ho raha hai?

## Hint

Socho ki cache prompt ke shuru se ek exact prefix match pe kaam karta hai, isliye order matter karta hai: jo har request me same rehta hai woh pehle, jo har baar badalta hai woh baad me.

## Model answer

- **Prompt caching kya hai:** jab naye prompt ka shuruaati hissa (prefix) kisi pichhli request ke prefix se bilkul same ho, to provider us prefix ki pehle se compute ki hui attention state (KV cache) dobara use karta hai, shuru se compute nahi karta.
- **Kya cache hota hai:** sirf input/prefix ka processing. Model ka output cache nahi hota; har request ka jawab naye sire se generate hota hai. Isliye ye response caching (poora jawab store karna) se alag hai.
- **Prefix match:** caching shuru se chalti hai aur pehle badle hue token pe ruk jaati hai. Beech me ek bhi character badla to uske baad ka sab dobara compute hota hai.
- **Order:** sabse stable cheez sabse pehle rakho: system prompt aur instructions, phir tool definitions, phir few-shot examples ya fixed documents, aur sabse end me dynamic cheezein jaise retrieved chunks, conversation history ka naya hissa aur user ka sawaal.
- **Cache todne wali galtiyan:** system prompt me current timestamp, request ID ya user ka naam daalna; tools ki list ka order ya JSON key order badalna; har request pe retrieved docs ko system prompt ke andar upar rakhna; conversation ke beech me system prompt edit karna.
- **Provider ka behaviour:** kuch providers automatic caching karte hain, kuch me cache breakpoint/marker dena padta hai. Aksar ek minimum prefix length hoti hai jiske neeche cache nahi banta, aur cache ki ek TTL hoti hai (kai providers me minutes ke order me). Exact numbers provider ke docs se confirm karo.
- **Cost aur latency:** cached input tokens aam taur pe kaafi sasta hote hain, aur pehli baar cache likhne pe kuch providers thoda extra charge karte hain. Fayda tabhi hai jab wahi prefix baar-baar reuse ho. Time-to-first-token lambe prefix pe noticeably kam hota hai.
- **Kab kam fayda:** chhote prompts, har request pe bilkul alag prefix, ya bahut kam traffic jahan cache TTL khatam hone se pehle reuse hi na ho.
- **Kaise measure karein:** API response ke usage me cached/cache-read input tokens dekho, cache hit rate track karo, aur before/after cost aur p50/p95 time-to-first-token compare karo.

## Analogy

Restaurant me har customer ko pehle wahi fixed menu aur rules bataye jaate hain, aur phir uska apna order liya jaata hai. Agar waiter fixed hissa yaad rakh le (cache), to har baar sirf naya order padhna padta hai. Lekin agar menu ke sabse upar roz ki date likhi ho aur woh roz badle, to "fixed" hissa bhi har din naya lagta hai aur yaad rakha hua kaam nahi aata.

## Diagram

```mermaid
flowchart LR
    A[System prompt + instructions] --> B[Tool definitions]
    B --> C[Fixed examples / docs]
    C --> D[Retrieved chunks]
    D --> E[Conversation history]
    E --> F[User ka sawaal]
    A -. stable prefix: cache hit .-> C
    D -. har request me badalta: dobara compute .-> F
```

## Code

```python
# Toy simulation: prefix caching reuses the longest common prefix of tokens.
PRICE_INPUT = 1.0       # normal input token (relative units)
PRICE_CACHED = 0.1      # cached input token, illustrative only
PRICE_CACHE_WRITE = 1.25

STABLE = ["system: support bot rules", "tools: get_order, refund_policy", "example: Q/A"]


def build_prompt(user_q, docs, timestamp=None, docs_first=False):
    head = [f"time: {timestamp}"] if timestamp else []
    if docs_first:  # bad layout: dynamic docs before the stable part
        return head + docs + STABLE + [user_q]
    return head + STABLE + docs + [user_q]


def common_prefix_len(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def simulate(name, prompts):
    cached_prev = None
    total_cost = 0.0
    hits = 0
    for p in prompts:
        reused = common_prefix_len(cached_prev, p) if cached_prev else 0
        fresh = len(p) - reused
        if reused:
            hits += 1
            total_cost += reused * PRICE_CACHED + fresh * PRICE_INPUT
        else:
            total_cost += fresh * PRICE_CACHE_WRITE
        cached_prev = p
    print(f"{name:28} requests={len(prompts)} cache_hits={hits} cost={total_cost:.2f}")


requests = [
    ("Where is my order?", ["doc: order tracking"]),
    ("Can I return shoes?", ["doc: return policy"]),
    ("When is my refund?", ["doc: refund timeline"]),
    ("Track order 4521", ["doc: order tracking"]),
]

good = [build_prompt(q, d) for q, d in requests]
with_time = [build_prompt(q, d, timestamp=f"12:0{i}") for i, (q, d) in enumerate(requests)]
docs_first = [build_prompt(q, d, docs_first=True) for q, d in requests]

simulate("stable prefix first", good)
simulate("timestamp at the top", with_time)
simulate("dynamic docs first", docs_first)
```

## Interview me kaise bolein

Prompt caching me provider prompt ke shuru ke exact same prefix ki computed state reuse karta hai, isliye input processing sasta aur fast hota hai, lekin output har baar naya generate hota hai.
Sabse zaroori baat order hai: system prompt, tools aur fixed examples pehle, aur retrieved docs, history aur user ka sawaal end me, kyunki prefix me ek bhi badlav uske baad ka cache tod deta hai.
Production me main system prompt se timestamps aur request IDs hataunga, tools ka order stable rakhunga, aur usage me cached tokens aur time-to-first-token track karke hit rate aur cost saving measure karunga.

## Nadeem ka jawab

_pending_

## Feedback

_pending_
