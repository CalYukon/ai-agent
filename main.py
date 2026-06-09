import argparse
import os

from prompts import system_prompt
from dotenv import load_dotenv
from google import genai
from google.genai import types
from call_function import available_functions, call_function

config=types.GenerateContentConfig(
    tools=[available_functions], system_instruction=system_prompt
)

def main() -> None:
    parser = argparse.ArgumentParser(description="AI Code Assistant")
    parser.add_argument("user_prompt", type=str, help="Prompt to send to Gemini")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")

    client = genai.Client(api_key=api_key)
    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]
    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")

    generate_content(client, messages, args.verbose)


def generate_content(
    client: genai.Client, messages: list[types.Content], verbose: bool
) -> None:
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=messages,
        config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt),
    )
    if not response.usage_metadata:
        raise RuntimeError("Gemini API response appears to be malformed")

    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)
    
    function_results = []
    if response.function_calls:
        for function_call in response.function_calls:
            function_call_result = call_function(function_call, verbose=verbose)
            if not function_call_result:
                raise RuntimeError("Function call result is None")
            elif not function_call_result.parts:
                raise RuntimeError("Function call result does not contain any parts")
            part = function_call_result.parts[0]
            if not part.function_response:
                raise RuntimeError("Function call result does not contain a function response")
            elif not part.function_response.response:
                raise RuntimeError("Function call result does not contain a valid response")

            function_results.append(part)

            if verbose:
                print(f"-> {part.function_response.response}")
    else:
        print("Response:")
        print(response.text)


if __name__ == "__main__":
    main()