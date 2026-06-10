from sqlalchemy.orm import Session
import json
import re

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from core.config import settings
from core.prompts import STORY_PROMPT
from models.story import Story, StoryNode
from core.models import StoryLLMResponse, StoryNodeLLM

class StoryGenerator:

  @classmethod
  def _extract_json_text(cls, response_text: str) -> str:
    text = response_text.strip()

    if text.startswith("```"):
      text = re.sub(r"^```(?:json)?\s*", "", text)
      text = re.sub(r"\s*```$", "", text)
      text = text.strip()

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
      text = text[start:end + 1]

    return text

  @classmethod
  def _parse_story_response(cls, story_parser: PydanticOutputParser, response_text: str) -> StoryLLMResponse:
    cleaned_text = cls._extract_json_text(response_text)

    try:
      return story_parser.parse(cleaned_text)
    except Exception:
      parsed_json = json.loads(cleaned_text)
      if "$defs" in parsed_json or "properties" in parsed_json:
        raise ValueError(
          "Model returned a JSON schema instead of story data. "
          "Expected top-level keys: title and rootNode."
        )
      return StoryLLMResponse.model_validate(parsed_json)

  @classmethod
  def _get_llm(cls):
    return ChatOpenAI(
      model = settings.OPENAI_MODEL,
      api_key = settings.OPENAI_API_KEY,
      base_url = settings.OPENAI_BASE_URL,
      temperature = 0.3,
      max_tokens = 8192,
    )

  @classmethod
  def _invoke_and_parse(cls, llm, prompt, story_parser: PydanticOutputParser, theme: str) -> StoryLLMResponse:
    messages = prompt.invoke({})
    raw_response = llm.invoke(messages)

    response_text = raw_response.content if hasattr(raw_response, "content") else raw_response

    try:
      return cls._parse_story_response(story_parser, response_text)
    except Exception as first_error:
      retry_prompt = ChatPromptTemplate.from_messages([
        ("system", STORY_PROMPT),
        ("human", f"Create the story with this theme: {theme}"),
        ("assistant", response_text),
        (
          "human",
          "Your previous response was invalid. Return ONLY one valid JSON object with "
          "title and rootNode. Do not return a schema. Keep the story exactly 3 levels deep. "
          "Do not include markdown or explanations."
        ),
      ])

      retry_response = llm.invoke(retry_prompt.invoke({}))
      retry_text = retry_response.content if hasattr(retry_response, "content") else retry_response

      try:
        return cls._parse_story_response(story_parser, retry_text)
      except Exception as retry_error:
        raise ValueError(
          f"Failed to parse story JSON after retry. "
          f"First error: {first_error}. Retry error: {retry_error}"
        ) from retry_error

  @classmethod
  def generate_story(cls, db: Session, session_id: str, theme: str = "fantasy") -> Story:
    llm = cls._get_llm()
    story_parser = PydanticOutputParser(pydantic_object = StoryLLMResponse)
    prompt =  ChatPromptTemplate.from_messages([
      (
        "system",
        STORY_PROMPT
      ),
      (
        "human",
        f"Create the story with this theme: {theme}"
      )
    ])

    story_structure = cls._invoke_and_parse(llm, prompt, story_parser, theme)

    story_db = Story(title = story_structure.title, session_id = session_id)
    db.add(story_db)
    db.flush()

    root_node_data = story_structure.rootNode
    if isinstance(root_node_data, dict):
      root_node_data = StoryNodeLLM.model_validate(root_node_data)

    cls._process_story_node(db, story_db.id, root_node_data, is_root = True)

    db.commit()
    return story_db
      
  @classmethod
  def _process_story_node(cls, db: Session, story_id: int, node_data: StoryNodeLLM, is_root: bool = False) -> StoryNode:
    node = StoryNode(
      story_id = story_id,
      content = node_data.content if hasattr(node_data, "content") else node_data["content"],
      is_root = is_root,
      is_ending = node_data.isEnding if hasattr(node_data, "isEnding") else node_data["isEnding"],
      is_winning_ending = node_data.isWinningEnding if hasattr(node_data, "isWinningEnding") else node_data["isWinningEnding"],
      options = []
    )
    db.add(node)
    db.flush()

    if not node.is_ending and (hasattr(node_data, "options") and node_data.options):
      options_list = []
      for option_data in node_data.options:
        next_node = option_data.nextNode

        if isinstance(next_node, dict):
          next_node = StoryNodeLLM.model_validate(next_node)

        child_node = cls._process_story_node(db, story_id, next_node, False)

        options_list.append({
          "text": option_data.text,
          "node_id": child_node.id
        })

      node.options = options_list
    
    db.flush()
    return node
