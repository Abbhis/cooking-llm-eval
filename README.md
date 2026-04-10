# Cooking LLM Evaluation: Claude Sonnet 4 vs Groq Llama 3.3

An automated evaluation framework that benchmarks LLM performance on domain-specific cooking questions, using GPT-4 as an impartial judge.

## Why This Exists

Choosing the right LLM for a product feature isn't just about benchmarks — it's about understanding the quality/cost/speed tradeoffs for your specific domain. This eval answers: **for a cooking assistant, can a cheaper/faster model match a premium one?**

## How It Works

```
50 cooking questions (5 categories) 
  → Claude Sonnet 4 + Groq Llama 3.3 both answer
    → GPT-4 scores each response (relevance, helpfulness, accuracy, clarity)
      → Automated comparison with cost/speed analysis
```

**Three-model architecture:**
- **Contestants:** Claude Sonnet 4 (Anthropic) and Llama 3.3 70B (via Groq)
- **Judge:** GPT-4 (OpenAI) — scores on a 1-10 scale across 4 criteria

## Results

| Metric | Claude Sonnet 4 | Groq Llama 3.3 |
|--------|-----------------|-----------------|
| **Avg Quality Score** | 9.50/10 | 9.29/10 |
| **Avg Response Time** | 6.76s | 1.37s |
| **Cost per Query** | $0.000959 | $0.000278 |
| **Total Tokens (50q)** | 15,978 | 23,542 |

**Key Findings:**
- Quality gap is only **0.21 points** (2.3%) — negligible for a cooking domain
- Groq is **4.9x faster** and **71% cheaper**
- At 10,000 users/month, Groq saves ~$7/month with virtually identical quality
- **Recommendation:** Groq Llama 3.3 for cooking assistants — the quality tradeoff doesn't justify the cost premium

## Question Categories

| Category | Count | Example |
|----------|-------|---------|
| Ingredient-based | 15 | "What can I make with chicken, rice, and broccoli?" |
| Dietary restrictions | 10 | "I'm vegan. What are good protein-rich dinner options?" |
| Cooking techniques | 10 | "How do I know when chicken is fully cooked?" |
| Substitutions | 10 | "What can I use instead of eggs in baking?" |
| Quick meals | 5 | "What's a healthy meal I can make in 15 minutes?" |

## Running It Yourself

### Prerequisites
- Python 3.11+
- API keys for Anthropic, OpenAI, and Groq

### Setup

```bash
pip install anthropic openai groq
```

Set your API keys as environment variables:
```bash
export ANTHROPIC_API_KEY="your-key"
export OPENAI_API_KEY="your-key"
export GROQ_API_KEY="your-key"
```

### Run

```bash
python main.py
```

Results are printed to the console and saved to `eval_results.json`.

## Project Structure

```
├── main.py                 # Evaluation script
├── questions.json           # 50 test questions across 5 categories
├── eval_results.json        # Full results with per-question scores
├── interview_dataset.json   # Extended dataset
└── pyproject.toml           # Dependencies
```

## Extending This

Swap in any model by adding a new `ask_[model]()` function — the judge and scoring pipeline stay the same. You could also:
- Add more question categories
- Change the judge model or scoring criteria
- Test with different system prompts or temperature settings

## Built With

- [Anthropic SDK](https://github.com/anthropics/anthropic-sdk-python) — Claude Sonnet 4
- [OpenAI SDK](https://github.com/openai/openai-python) — GPT-4 judge
- [Groq SDK](https://github.com/groq/groq-python) — Llama 3.3 70B
