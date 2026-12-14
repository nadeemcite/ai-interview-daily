---
day: 0
date: "2026-01-01"
topic_id: rag-chunk-size
bucket: RAG
subtopic: Chunk size and overlap tradeoffs
difficulty: medium
status: answered
---

## Sawaal

Tumhare RAG system mein documents ko chunks mein todna hai. Chunk size bada rakhein ya chhota? Overlap kyun use karte hain, aur tum sahi size kaise decide karoge?

## Hint

Do cheezein tolo: retrieval ki *precision* aur LLM ko milne wala *context*. Aur sochho: sentence beech mein kat jaye to kya hota hai?

## Model answer

- **Chhota chunk (~100-300 tokens):** precise match milta hai, lekin context kam; answer adhoora ho sakta hai.
- **Bada chunk (~800-1500 tokens):** context rich, lekin embedding "blur" ho jaati hai, noise badhta hai, aur token cost zyada.
- **Overlap (10-20%):** boundary pe kati hui baat dono chunks mein aa jaati hai, isliye info lose nahi hoti.
- **Structure-aware splitting:** headings / paragraphs / code blocks ke hisaab se todo, blind character split se behtar.
- **Decide kaise karein:** ek golden Q&A set banao, 3-4 sizes try karo, recall@k aur answer faithfulness measure karo. Guess mat karo, measure karo.
- **Advanced:** small-to-big (chhote chunk se search, bada parent chunk LLM ko do).

## Analogy

Kitaab mein se answer dhoondna: agar tum sirf ek line photocopy karo to context nahi milta; agar poora chapter photocopy karo to kaam ki line dhoondni mushkil. Ek paragraph + aas-paas ki ek line sabse kaam aati hai.

## Diagram

```mermaid
flowchart LR
    D[Document] --> S[Splitter: size + overlap]
    S --> C1[Chunk 1]
    S --> C2[Chunk 2]
    S --> C3[Chunk 3]
    C1 & C2 & C3 --> E[Embed]
    E --> V[(Vector DB)]
    Q[Query] --> R[Top-k retrieval]
    V --> R
    R --> L[LLM answer]
```

## Code

```python
def chunk(words, size, overlap):
    step = size - overlap
    return [words[i:i + size] for i in range(0, max(len(words) - overlap, 1), step)]


text = ("Refunds are allowed within 30 days. Digital goods are non refundable. "
        "Shipping fees are never refunded. Contact support to start a refund.").split()

for size, overlap in [(6, 0), (6, 2), (12, 3)]:
    chunks = chunk(text, size, overlap)
    print(f"size={size} overlap={overlap} -> {len(chunks)} chunks")
    for c in chunks:
        print("  ", " ".join(c))
```

## Interview me kaise bolein

Chunk size ek tradeoff hai: chhota chunk precise retrieval deta hai par context kam, bada chunk context deta hai par noise aur cost badhata hai.
Main 10-20% overlap ke saath, structure-aware splitting use karta hoon taaki boundary pe info na kate.
Production mein main golden dataset pe 3-4 sizes ka recall@k aur faithfulness compare karke final size choose karta hoon.

## Nadeem ka jawab

(Sample) Chunk size bada ho to context zyada milta hai but noise bhi. Chhota ho to precise hota hai. Overlap isliye ki beech mein sentence na kate. Main 500 tokens se start karunga aur test karunga.

## Feedback

- Accha: tradeoff sahi pakda aur overlap ka reason clear tha.
- Missing: "test karunga" ko concrete banao: kaunsa metric (recall@k, faithfulness) aur kaunsa dataset.
- Bonus point: small-to-big / parent-document retrieval mention karte to senior-level answer hota.
- Score: 7/10
