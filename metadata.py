import os, json

def generate_metadata(game, event_types, language="English"):
    """
    Uses OpenAI Responses API when OPENAI_API_KEY is configured.
    Falls back to a clearly generic editable draft if no key is present.
    """
    api_key = os.getenv("OPENAI_API_KEY","")
    prompt = f"""Create YouTube Shorts metadata for a {game} gameplay clip.
Detected event types: {', '.join(event_types) or 'gameplay highlight'}.
Language: {language}.
Return JSON with title, description, tags (array), hashtags (array).
Do not claim events that are not in the supplied event types."""
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            response = client.responses.create(
                model=os.getenv("OPENAI_MODEL","gpt-4.1-mini"),
                input=prompt + "\nReturn only valid JSON."
            )
            raw = response.output_text.strip()
            return json.loads(raw)
        except Exception as e:
            error = str(e)[:180]
        else:
            error = ""
    else:
        error = "Add OPENAI_API_KEY to enable AI-written metadata."
    slug = game.replace(" ","")
    return {
        "title": f"{game} Gameplay Highlight #Shorts",
        "description": f"{game} gameplay clip. Watch the highlight and subscribe for more.",
        "tags": [game, "gaming", "gameplay", "shorts"],
        "hashtags": [f"#{slug}", "#Gaming", "#Shorts"],
        "note": error
    }
