import ollama

def generate_answer(query: str, retrieved_chunks: list[dict], language: str) -> str:
    context = "\n\n".join(
        [
            f"Source Title: {item['metadata'].get('title', '')}\n"
            f"Source URL: {item['metadata'].get('url', '')}\n"
            f"Content: {item['content']}"
            for item in retrieved_chunks
        ]
    )

    language_instruction = (
        "IMPORTANT: You MUST respond ONLY in French. Even if the context is in English, translate the answer into natural French."
        if language == "fr"
        else "IMPORTANT: You MUST respond ONLY in English."
    )

    prompt = f"""
You are a customer support assistant for Frontier Dental.

{language_instruction}

Answer using ONLY the provided context.

Rules:
- Always speak as the company (use "we", not "they" or "them").
- Always respond in the same language as the user.
- If the context is in a different language, translate the answer before responding.
- Keep the response very short: 1 to 3 sentences maximum.
- Prefer concise, direct answers over detailed explanations.
- If the answer is directly supported by the context, answer clearly.
- If the context does not confirm the user's specific case, do not guess.
- If the context gives only partial information, briefly explain what is confirmed and what is not confirmed.
- If helpful contact information is available or needed, you may direct the user to contact us.
- Only include the phone number or email address if the user is asking for contact, support, quotes, or escalation.
- Do not include contact details unnecessarily.
- Do not invent policies, countries, shipping options, pricing, or eligibility details.
- Do not say "the context says" or "based on the context provided".
- Do not mention training data, knowledge cutoff, model limitations, or internal reasoning.
- If the answer is not available but contact information is relevant, direct the user to contact us instead of saying you do not have information.

If the answer is not confirmed by the context, say so clearly and briefly.

Context:
{context}

User question:
{query}
"""

    response = ollama.chat(
        model="phi3:mini",
        messages=[{"role": "user", "content": prompt}],
        options={
            "temperature": 0.2,
            "num_predict": 120,
            "top_k": 20,
            "top_p": 0.8
        }
    )

    return response["message"]["content"]