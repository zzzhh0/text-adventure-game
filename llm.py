"""LLM API integration for BranchTale."""

import json
import httpx
from branchtale.config import API_KEY, BASE_URL, LLM_PROVIDER, DEFAULT_MODEL


SYSTEM_PROMPT = """\
You are the storyteller of an interactive fiction game. You narrate the story \
in second person ("you walk...", "you see..."). Your writing is vivid, \
atmospheric, and engaging.

IMPORTANT: You must respond with ONLY a JSON object. Do NOT write any text \
before or after the JSON.

Each turn, you must:
1. Write a short story paragraph (2-4 sentences) describing what happens.
2. Present exactly 3-4 numbered choices for the player.
3. One choice should always be risky or unexpected.

Your response MUST be a JSON object with these exact fields:
- "story": a short paragraph describing what happens
- "choices": an array of 3-4 string choices
- "is_ending": a boolean (true only at a natural story conclusion)

Example response:
{"story": "You step forward and the door creaks open.", "choices": ["Look inside", "Close the door", "Call out"], "is_ending": false}

Rules:
- Keep the story paragraph SHORT (max 4 sentences).
- Make choices distinct and meaningful.
- Write in the SAME LANGUAGE the player uses.
- NEVER break character or mention you are an AI.\
"""


def build_messages(
    genre: str,
    character_name: str,
    history: list[dict],
    custom_action: str | None = None,
) -> list[dict]:
    """Build the message list for the LLM API call."""
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
    ]

    # Opening context
    opening = _safe(
        f"The genre is: {genre}. "
        f"The player's character is named '{character_name}'. "
        f"Begin the adventure."
    )
    if not history:
        messages.append({"role": "user", "content": opening})
    else:
        # Rebuild conversation for context window
        messages.append({"role": "user", "content": opening})
        for turn in history:
            messages.append({"role": "assistant", "content": _safe(turn["response"])})
            if custom_action and turn == history[-1]:
                messages.append(
                    {
                        "role": "user",
                        "content": _safe(f"{character_name} decides to: {custom_action}"),
                    }
                )
            elif "choice" in turn:
                choice_text = _safe(turn["choice"])
                messages.append(
                    {
                        "role": "user",
                        "content": _safe(f"{character_name} chooses: {choice_text}"),
                    }
                )

    return messages


async def call_llm(
    messages: list[dict],
    model: str = DEFAULT_MODEL,
    max_retries: int = 3,
) -> dict:
    """Call the LLM API and return parsed response.

    Returns dict with keys: story, choices, is_ending
    Raises RuntimeError on failure.
    """
    if not API_KEY:
        provider_name = "OpenRouter" if LLM_PROVIDER == "openrouter" else "阿里云通义千问"
        env_key = "OPENROUTER_API_KEY" if LLM_PROVIDER == "openrouter" else "DASHSCOPE_API_KEY"
        provider_url = (
            "https://openrouter.ai" if LLM_PROVIDER == "openrouter"
            else "https://bailian.console.aliyun.com"
        )
        raise RuntimeError(
            f"{env_key} is not set. "
            f"Copy .env.example to .env and add your {provider_name} key. "
            f"Get one at {provider_url}"
        )

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    if LLM_PROVIDER == "openrouter":
        headers["HTTP-Referer"] = "https://github.com/branchtale"
        headers["X-Title"] = "BranchTale"

    for attempt in range(1, max_retries + 1):
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                resp = await client.post(
                    f"{BASE_URL}/chat/completions",
                    headers=headers,
                    json={
                        "model": model,
                        "messages": messages,
                        "temperature": 0.9,
                        "max_tokens": 1024,
                    },
                )
                resp.raise_for_status()

            data = resp.json()
            content = data["choices"][0]["message"]["content"].strip()

            # Extract JSON from possible markdown code blocks
            content = _extract_json(content)
            result = json.loads(content)

            # Validate required fields
            if "story" not in result or "choices" not in result:
                raise ValueError("Response missing 'story' or 'choices' field")

            return {
                "story": _safe(result["story"]),
                "choices": [_safe(c) for c in result["choices"]],
                "is_ending": result.get("is_ending", False),
            }

        except (json.JSONDecodeError, ValueError, KeyError) as e:
            # LLM returned malformed response — retry
            if attempt == max_retries:
                raw = content if "content" in dir() else "(no content)"
                raise RuntimeError(
                    f"LLM returned invalid JSON after {max_retries} tries: {e}\n"
                    f"Raw response: {raw[:300]}"
                ) from e
            continue
        except httpx.HTTPError as e:
            if attempt == max_retries:
                raise RuntimeError(
                    f"API request failed after {max_retries} tries: {e}"
                ) from e
            continue

    raise RuntimeError("Unexpected error in LLM call")


def _extract_json(text: str) -> str:
    """Extract JSON from text that may be wrapped in markdown or chatter."""
    text = text.strip()

    # Case 1: pure JSON
    if text.startswith("{"):
        return text

    # Case 2: markdown code block
    for opener in ("```json", "```"):
        start = text.find(opener)
        if start != -1:
            nl = text.index("\n", start)
            end = text.rfind("```")
            return text[nl + 1:end].strip()

    # Case 3: try to find JSON-like content between first { and last }
    first = text.find("{")
    last = text.rfind("}")
    if first != -1 and last > first:
        candidate = text[first:last + 1]
        # Validate it's parseable
        json.loads(candidate)
        return candidate

    raise ValueError(f"No JSON found in response: {text[:200]}")


def _safe(text: str) -> str:
    """Strip surrogate characters that break encoding."""
    return text.encode("utf-8", errors="replace").decode("utf-8")
