---
day: 2
date: "2026-12-16"
topic_id: agent-react-loop
bucket: AI agents and tool use
subtopic: "ReAct loop: reason, act, observe"
difficulty: easy
status: missed
---

## Sawaal

Tum ek AI agent bana rahe ho jo "Mera order #4521 kahan hai, aur kya main ise return kar sakta hoon?" jaise sawaalon ka jawab deta hai. Iske liye use order-status API aur return-policy lookup jaise tools use karne padte hain. ReAct loop (reason, act, observe) kaise kaam karta hai, aur ek simple single LLM call se ye kaise behtar hai? Agent kab rukega, aur loop ko control me kaise rakhoge?

## Hint

Socho ki agent ko pehle kya pata karna hai aur uske result ke baad hi agla step decide hota hai, aur agar loop kabhi khatam hi na ho to kya hoga.

## Model answer

- **ReAct = Reasoning + Acting:** agent ek loop me chalta hai: **Reason** (sochta hai agla kya karna hai), **Act** (ek tool call karta hai), **Observe** (tool ka result padhta hai), phir result ke saath dobara reason karta hai.
- **Multi-step dependency:** pehle order status API se pata chalta hai ki order 10 din pehle deliver hua; is observation ke baad hi agent decide karta hai ki return policy check karni hai. Ek hi call me LLM ye facts nahi jaanta, guess karega to hallucination ho sakti hai.
- **Kab rukta hai:** jab agent ke paas final answer dene layak saari jaankari aa jaaye, to wo tool call ki jagah final answer deta hai.
- **Control:** max steps / max tool calls ki limit, har step ka timeout, same tool + same args repeat hone par loop todna, aur tool error ko observation ki tarah wapas dena taaki agent recover ya gracefully fail kare.
- **Trace:** har thought, action aur observation ko log karo (e.g. tracing tool me), taaki debug aur eval ho sake.
- **Tradeoff:** zyada steps = zyada latency aur token cost; simple sawaal ke liye single call hi kaafi hai.

## Analogy

Doctor ke paas jaana: doctor pehle symptoms sunta hai (reason), blood test likhta hai (act), report dekhta hai (observe), phir report ke hisaab se agla test ya final dawai decide karta hai. Har kadam pichhle result pe depend karta hai.

## Diagram

```mermaid
flowchart TD
    Q[User sawaal] --> R[Reason: agla step socho]
    R --> D{Final answer ready?}
    D -- Haan --> A[Final answer]
    D -- Nahi --> T[Act: tool call e.g. order status API]
    T --> O[Observe: tool result]
    O --> R
    R -. max steps / repeat .-> S[Stop: graceful fallback]
```

## Code

```python
# Tiny ReAct loop with fake tools (stdlib only)

def order_status(order_id):
    return {"order_id": order_id, "status": "delivered", "days_since_delivery": 10}

def return_policy(days):
    return "Return allowed within 7 days of delivery." if days > 7 else "Return allowed."

def react(question, max_steps=5):
    memory = {}
    seen = set()
    for step in range(1, max_steps + 1):
        # Reason: decide next action from what we have observed so far
        if "status" not in memory:
            action, arg = "order_status", "4521"
        elif "return" in question.lower() and "policy" not in memory:
            action, arg = "return_policy", memory["status"]["days_since_delivery"]
        else:
            s = memory["status"]
            ans = f"Order {s['order_id']} is {s['status']}."
            if "policy" in memory:
                ans += " " + memory["policy"]
            print(f"step {step}: reason -> final answer")
            return ans
        if (action, arg) in seen:
            return "Stopped: repeated action."
        seen.add((action, arg))
        print(f"step {step}: act -> {action}({arg})")
        # Observe
        result = order_status(arg) if action == "order_status" else return_policy(arg)
        memory["status" if action == "order_status" else "policy"] = result
        print(f"        observe -> {result}")
    return "Stopped: max steps reached, handing off to a human."

print(react("Where is my order #4521, and can I return it?"))
```

## Interview me kaise bolein

ReAct loop me agent baar-baar reason karta hai, ek tool call karta hai, aur uska observation dekhkar agla step decide karta hai, jab tak final answer na mil jaaye.
Single LLM call ke mukable ye isliye behtar hai kyunki multi-step sawaalon me agla step pichhle tool result pe depend karta hai, aur asli data se hallucination kam hoti hai.
Production me main max-steps limit, repeat-action detection aur har step ka trace rakhta hoon, aur limit cross hone par human ko handoff karta hoon.

## Nadeem ka jawab

_pending_

## Feedback

_pending_
