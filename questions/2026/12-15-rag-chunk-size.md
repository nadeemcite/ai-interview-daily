---
day: 1
date: "2026-12-15"
topic_id: rag-chunk-size
bucket: RAG
subtopic: Chunk size and overlap tradeoffs
difficulty: medium
status: missed
---

## Sawaal

Tumhare company ke 500-page policy PDFs pe RAG chatbot bana hai, lekin users bol rahe hain ki answers adhoore ya galat aate hain. Tum chunking ke angle se kaise debug karoge, aur chunk size aur overlap kaise tune karoge?

## Hint

Pehle dekho ki sahi passage retrieve ho raha hai ya nahi (retrieval vs generation), phir sochho ki chunk bahut chhota ya bahut bada hone se kya toot sakta hai.

## Model answer

- **Pehle diagnose karo:** 20-30 failing queries lo, dekho top-k mein sahi text aaya ya nahi. Nahi aaya to retrieval/chunking problem hai, aaya par answer galat to prompt/LLM problem.
- **Bahut chhota chunk:** sentence ya table row kat jaati hai, context lost, answer adhoora.
- **Bahut bada chunk:** embedding "blur" hoti hai, noise badhta hai, token cost aur latency badhti hai.
- **Overlap (10-20%):** boundary pe kati hui baat dono chunks mein aati hai.
- **Structure-aware split:** headings, paragraphs, tables ke hisaab se todo, blind character split nahi.
- **Tune kaise:** golden Q&A set pe 3-4 sizes (e.g. 256/512/1024 tokens) try karo, recall@k aur faithfulness measure karo.
- **Advanced:** small-to-big: chhote chunk se search, parent chunk LLM ko do.

## Analogy

Kitaab mein se answer dhoondna: sirf ek line photocopy karoge to context nahi milega, poora chapter karoge to kaam ki line dhoondni mushkil. Ek paragraph plus aas-paas ki line best hai.

## Diagram

```mermaid
flowchart LR
    D[Policy PDF] --> S[Splitter: size + overlap]
    S --> C[Chunks]
    C --> E[Embed]
    E --> V[(Vector DB)]
    Q[User query] --> R[Top-k retrieval]
    V --> R
    R --> L[LLM answer]
    R -. check .-> M[recall@k on golden set]
```

## Code

```python
def chunk(words, size, overlap):
    step = size - overlap
    return [words[i:i + size] for i in range(0, max(len(words) - overlap, 1), step)]


text = ("Employees get 18 days of paid leave. Unused leave carries over up to 5 days. "
        "Sick leave needs a doctor note after 2 days. Managers approve all leave.").split()

for size, overlap in [(6, 0), (6, 2), (10, 2)]:
    chunks = chunk(text, size, overlap)
    print(f"size={size} overlap={overlap} -> {len(chunks)} chunks")
    for c in chunks:
        print("  ", " ".join(c))
```

## Interview me kaise bolein

Sabse pehle main check karta hoon ki sahi chunk retrieve ho raha hai ya nahi, kyunki chunking aur generation ki problems alag hoti hain.
Chunk size ek tradeoff hai: chhota precise par context-poor, bada context-rich par noisy aur costly; isliye 10-20% overlap aur structure-aware splitting use karta hoon.
Production mein golden dataset pe 3-4 sizes ka recall@k aur faithfulness compare karke size choose karta hoon.

## Nadeem ka jawab

_pending_

## Feedback

_pending_
