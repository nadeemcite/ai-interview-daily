# ai-interview-daily

**Hinglish:** Roz ek AI-engineer interview ka sawaal. Main chat mein jawab deta hoon, phir mera jawab + feedback yahan commit hota hai. Ek din, ek concept: RAG, agents, evals, system design, production gotchas aur bahut kuch.

**English:** A daily AI-engineer interview question series in Hinglish. Every day one question is asked in chat, I answer it, and my answer plus feedback are committed here. Sundays are 5-question mock rounds.

## How it works

1. A daily routine picks the next topic from [`topics.yaml`](topics.yaml) using `topic_index` in [`state.json`](state.json) and asks one question.
2. It creates `questions/YYYY/MM-DD-<slug>.md` from [`templates/question.md`](templates/question.md) with `status: asked`.
3. Nadeem answers in chat. The routine fills `## Nadeem ka jawab` and `## Feedback` and sets `status` to `answered` (or `missed` if skipped), then updates `state.json`.
4. On Sundays a mock round is written to `mocks/YYYY-MM-DD.md` ([`templates/mock.md`](templates/mock.md)): 5 short questions from that week's topics plus a score.
5. `python scripts/update_index.py` regenerates the index below from the front matter of every question file.
6. `python scripts/check.py` validates all files; CI runs it plus the tests on every push and pull request.

### Question file format

Each file has YAML front matter (`day`, `date`, `topic_id`, `bucket`, `subtopic`, `difficulty`, `status`) and these sections, in this exact order:
`Sawaal`, `Hint`, `Model answer`, `Analogy`, `Diagram` (mermaid), `Code` (runnable Python), `Interview me kaise bolein`, `Nadeem ka jawab`, `Feedback`.
See [`examples/sample-question.md`](examples/sample-question.md).

### Local setup

```bash
pip install -r requirements-dev.txt
python scripts/check.py
python scripts/update_index.py
pytest
```

## Index

<!-- INDEX:START -->
| Day | Date | Topic | Question | Status |
|---|---|---|---|---|
| 5 | 2026-12-19 | Prompt caching: what to cache and why | [Tumhara RAG chatbot har request pe lagbhag 6,000 tokens ka input bhejta hai: ek lamba system prompt, tool def…](questions/2026/12-19-prod-prompt-caching.md) | asked |
| 4 | 2026-12-18 | Design a customer-support chatbot at scale | [Ek badi e-commerce company tumse kehti hai: "Hamare liye ek customer-support chatbot design karo jo roz lakho…](questions/2026/12-18-design-support-chatbot.md) | missed |
| 3 | 2026-12-17 | Building a golden dataset | [Tumne ek RAG chatbot banaya hai jo HR policy documents pe sawaalon ka jawab deta hai. Har prompt change ke ba…](questions/2026/12-17-eval-golden-dataset.md) | missed |
| 2 | 2026-12-16 | ReAct loop: reason, act, observe | [Tum ek AI agent bana rahe ho jo "Mera order #4521 kahan hai, aur kya main ise return kar sakta hoon?" jaise s…](questions/2026/12-16-agent-react-loop.md) | missed |
| 1 | 2026-12-15 | Chunk size and overlap tradeoffs | [Tumhare company ke 500-page policy PDFs pe RAG chatbot bana hai, lekin users bol rahe hain ki answers adhoore…](questions/2026/12-15-rag-chunk-size.md) | missed |
<!-- INDEX:END -->

## License

[MIT](LICENSE)
