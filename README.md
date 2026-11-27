# Assignment 02 — Messy Text to JSON

## Overview

A Python command-line application that converts unstructured job advertisements into structured JSON using the Gemini API and Pydantic.

This project was developed for Week 2 of the IEC Agentic AI Developer program.

## Features

- Extracts eight fields from messy job advertisements.
- Uses Gemini structured output.
- Validates responses using Pydantic.
- Retries invalid responses with validation error feedback.
- Limits validation attempts to three.
- Handles missing values and edge cases.
- Separates JSON output from diagnostic logs.
- Loads API credentials securely from environment variables.

## Technology Stack

- Python 3.12
- uv
- Google Gen AI SDK
- Pydantic
- python-dotenv

## Installation

1. Clone the repository.
2. Open the project directory.
3. Install dependencies using `uv sync`.
4. Copy `.env.example` to `.env`.
5. Add your Gemini API key to `.env`.
6. Set `GEMINI_MODEL` to an available Gemini model that supports structured output.

## Usage

Run the following command:

`uv run extract.py "Hiring Python Developer at Tech Solutions. Skills Python and SQL."`

The application returns a validated JSON object.

## Schema

| Field           | Type            |
| --------------- | --------------- |
| job_title       | Optional string |
| company         | Optional string |
| location        | Optional string |
| salary          | Optional string |
| experience      | Optional string |
| skills          | List of strings |
| employment_type | Optional string |
| work_mode       | Optional string |

Missing text fields default to null. Missing skills default to an empty array.

## Project Structure

- `extract.py`: Main CLI application and validated LLM wrapper.
- `schema.py`: Pydantic Extracted model.
- `prompts/extract.txt`: Extraction instructions.
- `samples/inputs.json`: Five test inputs.
- `samples/outputs.json`: Generated test results.
- `run_samples.py`: Automated sample runner.
- `test_extract.py`: Unit tests for validation and retries.
- `.env.example`: Example environment configuration.

## Testing

Run all five sample inputs:

`uv run run_samples.py`

Run unit tests:

`uv run python -m unittest test_extract -v`

The sample set includes three normal inputs and two edge cases: empty text and a prompt injection attempt.

## Error Handling

Invalid model responses are validated using Pydantic. When validation fails, the error is sent back to the model as part of the next request.

The application stops after three unsuccessful validation attempts.

Successful JSON responses are printed to stdout. Diagnostic logs and errors are printed to stderr.

## Security

API keys are loaded from the `.env` file. The `.env` file is excluded from Git using `.gitignore`.

Input advertisements are treated as untrusted data. Extraction instructions and schema validation help reduce prompt injection risks.

## Limitations

Schema validation verifies the output structure, not the factual accuracy of every extracted value. Model-generated information should be compared with the original advertisement.

Separate automatic HTTP retries are not implemented.

## AI Assistance

AI assistance was used for understanding the assignment, developing the implementation and learning Python concepts. The code should be reviewed and understood before submission.
