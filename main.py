"""
LLM Evaluation: Claude Sonnet 4 vs Groq Llama 3.3
Judge: GPT-4 Turbo
"""

import anthropic
from openai import OpenAI
from groq import Groq
import json
import time
import os
from statistics import mean

print("🍳 COOKING LLM EVALUATION")
print("=" * 60)
print("Testing: Claude Sonnet 4 vs Groq Llama 3.3")
print("Judge: GPT-4 Turbo")
print("=" * 60 + "\n")

# ============ GET API KEYS FROM SECRETS ============
ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY')
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
GROQ_API_KEY = os.environ.get('GROQ_API_KEY')

# Validate keys exist
if not all([ANTHROPIC_API_KEY, OPENAI_API_KEY, GROQ_API_KEY]):
    print("❌ ERROR: Missing API keys!")
    print("Please add these in Replit Secrets (left sidebar, lock icon):")
    print("  - ANTHROPIC_API_KEY")
    print("  - OPENAI_API_KEY")
    print("  - GROQ_API_KEY")
    exit(1)

# Initialize clients
claude_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
openai_client = OpenAI(api_key=OPENAI_API_KEY)
groq_client = Groq(api_key=GROQ_API_KEY)

# ============ LOAD QUESTIONS ============
try:
    with open('questions.json', 'r') as f:
        questions = json.load(f)
    print(f"✅ Loaded {len(questions)} test questions\n")
except FileNotFoundError:
    print("❌ ERROR: questions.json not found!")
    print("Make sure you created questions.json in the files panel")
    exit(1)

# ============ HELPER FUNCTIONS ============


def ask_claude(question):
    """Get response from Claude Sonnet 4"""
    start_time = time.time()
    try:
        message = claude_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=500,
            messages=[{
                "role": "user",
                "content": question
            }])
        # Correctly get the text content from Claude's response blocks
        response_text = ""
        for block in message.content:
            # Use getattr with a default to safely access 'text' attribute
            # This handles different block types without triggering type checker errors
            text_val = getattr(block, 'text', None)
            if text_val:
                response_text += text_val
        
        response_time = time.time() - start_time
        return {
            "response": response_text,
            "time": response_time,
            "tokens": message.usage.input_tokens + message.usage.output_tokens
        }
    except Exception as e:
        print(f"   ❌ Claude error: {e}")
        return {"response": "ERROR", "time": 0, "tokens": 0}


def ask_groq(question):
    """Get response from Groq Llama 3.3"""
    start_time = time.time()
    try:
        chat_completion = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{
                "role": "user",
                "content": question
            }],
            max_tokens=500)
        response_time = time.time() - start_time
        # Safely handle usage and content
        content = chat_completion.choices[0].message.content or ""
        tokens = 0
        if chat_completion.usage:
            tokens = chat_completion.usage.total_tokens

        return {
            "response": content,
            "time": response_time,
            "tokens": tokens
        }
    except Exception as e:
        print(f"   ❌ Groq error: {e}")
        return {"response": "ERROR", "time": 0, "tokens": 0}


def judge_response(question, response, model_name):
    """Use GPT-4 as judge to score the response"""
    judge_prompt = f"""You are an expert cooking evaluator. Rate this AI's cooking advice.

Question: {question}

AI Response ({model_name}):
{response}

Rate on these criteria (1-10 scale):
1. Relevance: Does it directly answer the question?
2. Helpfulness: Is it actionable and practical?
3. Accuracy: Is the cooking information correct and safe?
4. Clarity: Is it easy to understand?

Return ONLY valid JSON (no markdown, no explanation):
{{
  "relevance": X,
  "helpfulness": X,
  "accuracy": X,
  "clarity": X,
  "overall": X.X
}}

Be objective and fair. Score based on quality, not model preference."""

    try:
        response_obj = openai_client.chat.completions.create(
            model="gpt-4-turbo",
            messages=[{
                "role": "user",
                "content": judge_prompt
            }],
            max_tokens=150,
            temperature=0.3  # Lower temp for more consistent scoring
        )

        raw_content = response_obj.choices[0].message.content
        result_text = raw_content.strip() if raw_content else "{}"

        # Clean up response (remove markdown if present)
        if "```" in result_text:
            result_text = result_text.split("```")[1]
            if result_text.startswith("json"):
                result_text = result_text[4:]

        result_text = result_text.strip()
        scores = json.loads(result_text)

        return scores

    except Exception as e:
        print(f"   ⚠️  Judge error for {model_name}: {e}")
        # Return middle scores on error
        return {
            "relevance": 5.0,
            "helpfulness": 5.0,
            "accuracy": 5.0,
            "clarity": 5.0,
            "overall": 5.0
        }


# ============ RUN EVALUATION ============

results = {
    "claude": {
        "scores": [],
        "times": [],
        "tokens": [],
        "responses": []
    },
    "groq": {
        "scores": [],
        "times": [],
        "tokens": [],
        "responses": []
    }
}

total_questions = len(questions)
print(f"🚀 Starting evaluation with {total_questions} questions...\n")

for i, q in enumerate(questions, 1):
    question_text = q["question"]

    # Progress indicator
    print(f"📝 Question {i}/{total_questions}: {question_text[:60]}...")

    # Get Claude response
    print(f"   🤖 Asking Claude Sonnet 4...")
    claude_result = ask_claude(question_text)

    # Get Groq response
    print(f"   🤖 Asking Groq Llama 3.3...")
    groq_result = ask_groq(question_text)

    # Judge Claude
    print(f"   ⚖️  GPT-4 judging Claude...")
    claude_scores = judge_response(question_text, claude_result["response"],
                                   "Claude")

    # Judge Groq
    print(f"   ⚖️  GPT-4 judging Groq...")
    groq_scores = judge_response(question_text, groq_result["response"],
                                 "Groq")

    # Store results
    results["claude"]["scores"].append(claude_scores["overall"])
    results["claude"]["times"].append(claude_result["time"])
    results["claude"]["tokens"].append(claude_result["tokens"])
    results["claude"]["responses"].append(
        claude_result["response"][:100])  # First 100 chars

    results["groq"]["scores"].append(groq_scores["overall"])
    results["groq"]["times"].append(groq_result["time"])
    results["groq"]["tokens"].append(groq_result["tokens"])
    results["groq"]["responses"].append(groq_result["response"][:100])

    # Show quick comparison
    print(
        f"   📊 Claude: {claude_scores['overall']:.1f}/10 ({claude_result['time']:.1f}s)"
    )
    print(
        f"   📊 Groq:   {groq_scores['overall']:.1f}/10 ({groq_result['time']:.1f}s)\n"
    )

    # Small delay to avoid rate limits
    time.sleep(0.5)

# ============ CALCULATE FINAL RESULTS ============

print("\n" + "=" * 60)
print("📊 FINAL RESULTS")
print("=" * 60 + "\n")

# Calculate costs (approximate per million tokens)
CLAUDE_PRICE = 3.0  # $3 per million tokens
GROQ_PRICE = 0.59  # $0.59 per million tokens


def calculate_cost(tokens, price_per_million):
    return (tokens / 1_000_000) * price_per_million


# Claude results
claude_avg_score = mean(results["claude"]["scores"])
claude_avg_time = mean(results["claude"]["times"])
claude_total_tokens = sum(results["claude"]["tokens"])
claude_cost = calculate_cost(claude_total_tokens, CLAUDE_PRICE)
claude_cost_per_query = claude_cost / len(questions)

print("=" * 20 + " CLAUDE SONNET 4 " + "=" * 20)
print(f"  📈 Average Quality Score:    {claude_avg_score:.2f}/10")
print(f"  ⚡ Average Response Time:    {claude_avg_time:.2f}s")
print(f"  💰 Total Cost ({len(questions)} queries):  ${claude_cost:.4f}")
print(f"  💵 Cost per Query:           ${claude_cost_per_query:.6f}")
print(f"  🔢 Total Tokens:             {claude_total_tokens:,}")
print()

# Groq results
groq_avg_score = mean(results["groq"]["scores"])
groq_avg_time = mean(results["groq"]["times"])
groq_total_tokens = sum(results["groq"]["tokens"])
groq_cost = calculate_cost(groq_total_tokens, GROQ_PRICE)
groq_cost_per_query = groq_cost / len(questions)

print("=" * 20 + " GROQ LLAMA 3.3 " + "=" * 20)
print(f"  📈 Average Quality Score:    {groq_avg_score:.2f}/10")
print(f"  ⚡ Average Response Time:    {groq_avg_time:.2f}s")
print(f"  💰 Total Cost ({len(questions)} queries):  ${groq_cost:.4f}")
print(f"  💵 Cost per Query:           ${groq_cost_per_query:.6f}")
print(f"  🔢 Total Tokens:             {groq_total_tokens:,}")
print()

# ============ COMPARISON & RECOMMENDATION ============

quality_diff = claude_avg_score - groq_avg_score
quality_diff_pct = (quality_diff / claude_avg_score) * 100
speed_diff = claude_avg_time / groq_avg_time
cost_savings_pct = ((claude_cost_per_query - groq_cost_per_query) /
                    claude_cost_per_query) * 100

print("=" * 60)
print("🔍 COMPARISON")
print("=" * 60)
print(
    f"  Quality Difference:  {quality_diff:+.2f} points ({quality_diff_pct:+.1f}%)"
)
print(f"  Speed Advantage:     Groq is {speed_diff:.1f}x faster")
print(f"  Cost Savings:        Groq is {cost_savings_pct:.0f}% cheaper")
print()

print("=" * 60)
print("💡 RECOMMENDATION FOR COOKING ASSISTANT")
print("=" * 60)

if quality_diff < 0.5:  # Less than 0.5 point difference
    recommendation = "GROQ"
    reason = "Quality difference is negligible while cost/speed advantages are massive"
elif quality_diff < 1.0:  # Less than 1 point difference
    recommendation = "GROQ"
    reason = "Small quality tradeoff justified by major cost and speed improvements"
else:
    recommendation = "CLAUDE"
    reason = "Quality difference is significant enough to justify higher cost"

print(f"  ✅ Recommended Model: {recommendation}")
print(f"  📝 Reasoning: {reason}")
print()

if recommendation == "GROQ":
    print("  For a cooking assistant (low-stakes domain):")
    print(
        f"  • Quality: {groq_avg_score:.1f}/10 is excellent for cooking advice"
    )
    print(
        f"  • Cost: ${groq_cost_per_query:.4f} vs ${claude_cost_per_query:.4f} per conversation"
    )
    print(
        f"  • Speed: {groq_avg_time:.1f}s vs {claude_avg_time:.1f}s improves UX"
    )
    print(
        f"  • At 10,000 users/month: Save ${(claude_cost_per_query - groq_cost_per_query) * 10000:.0f}/month"
    )

print("\n" + "=" * 60)
print("✅ EVALUATION COMPLETE!")
print("=" * 60)

# Save detailed results to file
output_data = {
    "summary": {
        "claude": {
            "avg_score": claude_avg_score,
            "avg_time": claude_avg_time,
            "cost_per_query": claude_cost_per_query,
            "total_tokens": claude_total_tokens
        },
        "groq": {
            "avg_score": groq_avg_score,
            "avg_time": groq_avg_time,
            "cost_per_query": groq_cost_per_query,
            "total_tokens": groq_total_tokens
        },
        "comparison": {
            "quality_difference": quality_diff,
            "speed_multiplier": speed_diff,
            "cost_savings_percent": cost_savings_pct,
            "recommendation": recommendation
        }
    },
    "detailed_results": results
}

with open('eval_results.json', 'w') as f:
    json.dump(output_data, f, indent=2)

print("\n💾 Detailed results saved to: eval_results.json")
print("📁 You can download this file from the Files panel")
print("\n🎉 Use these numbers in your PRD and resume!")
