
import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, ValidationError

from schema import Extracted


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

PROMPT_PATH = BASE_DIR / "prompts" / "extract.txt"

MAX_ATTEMPTS = 3


def call_model(
    client,
    model,
    message: str,
    schema: type[BaseModel]
) -> str:

    response = client.interactions.create(
        model=model,
        input=message,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": schema.model_json_schema()
        }
    )

    return response.output_text or ""


def ask(
    client,
    model,
    prompt: str,
    schema: type[BaseModel]
) -> BaseModel:

    message = prompt

    for attempt in range(1, MAX_ATTEMPTS + 1):

        print(
            f"Attempt {attempt}/{MAX_ATTEMPTS}",
            file=sys.stderr
        )

        text = call_model(
            client,
            model,
            message,
            schema
        )

        try:

            result = schema.model_validate_json(text)

            print(
                "Validation successful.",
                file=sys.stderr
            )

            return result

        except ValidationError as error:

            print(
                f"Validation failed: {error}",
                file=sys.stderr
            )

            message = (
                f"{prompt}\n\n"
                f"Your previous response was invalid.\n"
                f"Validation error:\n{error}\n"
                "Correct the errors and return only valid JSON."
            )

    raise RuntimeError(
        "Model failed to return valid JSON after 3 attempts."
    )


def main() -> int:

    parser = argparse.ArgumentParser(
        description="Convert messy job posts into structured JSON."
    )

    parser.add_argument(
        "text",
        help="Messy job advertisement text"
    )

    args = parser.parse_args()

    try:

        api_key = os.getenv("GEMINI_API_KEY")

        model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is missing. "
                "Please configure your .env file."
            )

        client = genai.Client(
    api_key=api_key,
    http_options=genai.types.HttpOptions(
        timeout=30000,
        retry_options=genai.types.HttpRetryOptions(
            attempts=1
        )
    )
)

        prompt_template = PROMPT_PATH.read_text(
            encoding="utf-8"
        )

        prompt = (
            prompt_template
            + "\n\nJob advertisement as a JSON string:\n"
            + json.dumps(args.text, ensure_ascii=False)
        )

        result = ask(
            client,
            model,
            prompt,
            Extracted
        )

        print(result.model_dump_json(indent=2))

        return 0

    except Exception as error:

        print(
            f"Error: {error}",
            file=sys.stderr
        )

        return 1


if __name__ == "__main__":
    sys.exit(main())
