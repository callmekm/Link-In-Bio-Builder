"""
AI service for generating or improving bio/taglines.

Uses OpenAI if OPENAI_API_KEY is set; otherwise returns safe mock text for demos.
"""

import os
import random


def generate_bio(title: str, bio: str, style: str = "professional"):
    """
    Generate an improved bio or tagline (1–2 sentences).

    Args:
        title: Page name / title
        bio: Original user bio
        style: "short", "professional", or "fun"

    Returns:
        dict with keys:
            - primary: str (main text to save in ai_bio)
            - variants: list[str] (up to 3 alternative wordings)
    """
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()

    if api_key:
        try:
            return _generate_with_openai(title, bio, style, api_key)
        except Exception:
            # Fall back to mock if API fails during demo
            pass

    return _generate_mock(title, bio, style)


def _generate_mock(title: str, bio: str, style: str) -> dict:
    """Offline fallback — always works without an API key."""
    title = (title or "Creator").strip()
    bio = (bio or "").strip()
    short_bio = bio[:80] + ("…" if len(bio) > 80 else "")

    templates = {
        "short": [
            f"{title} — {short_bio or 'Find all my links below.'}",
            f"Hey, I'm {title}. Tap the links to connect.",
        ],
        "professional": [
            f"Professional bio for {title}: {bio or 'Welcome to my link hub.'} Connect with me through my links below.",
            f"{title} | {bio or 'Explore my work and social profiles via the links on this page.'}",
        ],
        "fun": [
            f"✨ {title} here! {bio or 'Your new favorite link stash.'} Don't forget to click everything 👇",
            f"Plot twist: {title} has links. {bio or 'Spoiler: they are awesome.'} Scroll down!",
        ],
    }

    pool = templates.get(style, templates["professional"])
    primary = random.choice(pool)
    variants = [v for v in pool if v != primary]
    # Add one more variant for variety
    other_style = "fun" if style != "fun" else "short"
    extra = random.choice(templates[other_style])
    if extra not in variants and extra != primary:
        variants.append(extra)

    return {"primary": primary, "variants": variants[:3]}


def _generate_with_openai(title: str, bio: str, style: str, api_key: str) -> dict:
    """Call OpenAI API when a key is available (optional)."""
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    style_hint = {
        "short": "Keep it very brief (one short sentence).",
        "professional": "Sound polished and professional (1-2 sentences).",
        "fun": "Sound playful and friendly (1-2 sentences).",
    }.get(style, "Sound professional (1-2 sentences).")

    prompt = (
        f"Write a link-in-bio tagline for someone named '{title}'. "
        f"Their current bio: '{bio}'. {style_hint} "
        "Also provide 2 alternate versions, each on its own line prefixed with 'ALT:'."
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "You write short social profile taglines only. No hashtags unless fun style.",
            },
            {"role": "user", "content": prompt},
        ],
        max_tokens=200,
    )

    text = response.choices[0].message.content.strip()
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    primary = lines[0]
    variants = []
    for line in lines[1:]:
        if line.upper().startswith("ALT:"):
            variants.append(line[4:].strip())
        else:
            variants.append(line)
    return {"primary": primary, "variants": variants[:3]}
