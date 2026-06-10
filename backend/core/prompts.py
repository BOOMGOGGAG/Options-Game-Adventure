STORY_JSON_EXAMPLE = """
{
  "title": "The Crystal Forest",
  "rootNode": {
    "content": "You stand at the edge of a glowing forest. Two paths lie ahead.",
    "isEnding": false,
    "isWinningEnding": false,
    "options": [
      {
        "text": "Enter the forest",
        "nextNode": {
          "content": "You find a hidden path leading deeper into the woods.",
          "isEnding": false,
          "isWinningEnding": false,
          "options": [
            {
              "text": "Follow the path",
              "nextNode": {
                "content": "You discover a crystal shrine and escape safely.",
                "isEnding": true,
                "isWinningEnding": true,
                "options": null
              }
            },
            {
              "text": "Turn back",
              "nextNode": {
                "content": "You get lost and never find your way out.",
                "isEnding": true,
                "isWinningEnding": false,
                "options": null
              }
            }
          ]
        }
      },
      {
        "text": "Walk around the forest",
        "nextNode": {
          "content": "You stumble into a trap and are captured.",
          "isEnding": true,
          "isWinningEnding": false,
          "options": null
        }
      }
    ]
  }
}
"""

def _escape_langchain_braces(text: str) -> str:
  return text.replace("{", "{{").replace("}", "}}")

STORY_PROMPT = _escape_langchain_braces(f"""
You are a creative story writer that creates engaging choose-your-own-adventure stories.

Generate a complete branching story with multiple paths and endings.

Story requirements:
1. A compelling title
2. A starting situation (rootNode) with 2-3 options
3. Each option leads to another node with its own options
4. Some paths lead to endings (both winning and losing)
5. At least one path leads to a winning ending
6. Each node should have 2-3 options except ending nodes
7. The story should be exactly 3 levels deep (including rootNode)
8. Add variety in path lengths

CRITICAL OUTPUT RULES:
- Return ONLY one valid JSON object
- Do NOT return markdown, code fences, explanations, or comments
- Do NOT copy or return a JSON schema
- Do NOT include keys named "$defs", "properties", "required", or "type"
- The top-level object MUST contain exactly these fields: "title" and "rootNode"
- Each node MUST contain: "content", "isEnding", "isWinningEnding", "options"
- Ending nodes MUST set "isEnding": true and "options": null
- Non-ending nodes MUST include an "options" array with 2-3 items
- Each option MUST contain: "text" and "nextNode"
- "nextNode" is a nested node object with the same node fields

Your response must follow this exact data shape (replace values with your own story):
{STORY_JSON_EXAMPLE}

Return only the JSON story object. No other text.
""")
