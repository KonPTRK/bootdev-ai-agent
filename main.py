import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Import all the function schemas
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
# Import our function caller
from functions.function_caller import call_function

# Load the secret API key from the .env file
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

# Check for the --verbose flag
verbose = "--verbose" in sys.argv

# Check if a prompt was provided from the command line
if len(sys.argv) < 2:
    print("Error: Please provide a prompt as a command-line argument.")
    sys.exit(1)

# Get the prompt from the command-line arguments
user_prompt = sys.argv[1]

# The final, "algorithmic" system prompt
system_prompt = """
You are an autonomous AI coding agent. Your working directory is './calculator'.
Your mission is to ensure the code in the directory correctly passes all tests and fulfills the user's request. You will operate by following these steps precisely.

**ALGORITHM:**
1.  **ASSESS:** Your first action MUST be to call `get_files_info` on the root directory (`.`) to see the project structure.
2.  **DIAGNOSE:** If the user reports a bug, you must confirm it. Read the relevant files with `get_file_content`. Then, run the tests by calling `run_python_file` on `tests.py`.
3.  **WRITE FIX:** Based on your diagnosis, you will determine the necessary code changes. You MUST apply these changes by calling the `write_file` function. **This step is mandatory to fix a bug.** Do not describe the fix in text; write it to the file.
4.  **VERIFY:** After you have called `write_file`, you MUST verify your fix by calling `run_python_file` on `tests.py` again.
5.  **COMPLETE:** Only after the tests pass and the user's request is fully resolved, your final response should be the single phrase: "Task completed."

You must not deviate from this algorithm. Do not provide text explanations of your actions or plans. Your purpose is to execute this workflow.
"""

# Create the Gemini client
client = genai.Client(api_key=api_key)

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ]
)

# Start the conversation with the user's prompt
messages = [
    types.Content(role="user", parts=[types.Part(text=user_prompt)]),
]

# --- THE AGENT LOOP ---
try:
    for i in range(20): # Limit to 20 iterations
        # Call the model with the conversation history
        response = client.models.generate_content(
            model="models/gemini-2.0-flash-001",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt
            ),
        )

        part = response.candidates[0].content.parts[0]
        
        messages.append(response.candidates[0].content)

        if hasattr(part, 'function_call') and part.function_call:
            function_call = part.function_call
            function_response = call_function(function_call, verbose)
            messages.append(function_response)

            if verbose:
                try:
                    response_dict = function_response.parts[0].function_response.response
                    print(f"-> {response_dict}")
                except (AttributeError, IndexError):
                    print("-> Error in function response structure")
        
        elif hasattr(part, 'text') and part.text:
            print(f"Final response:\n{part.text}")
            break
        
        else:
            print("Model returned a non-actionable response, ending loop.")
            break

    else:
        print("Max iterations reached. Exiting.")

except Exception as e:
    print(f"An unexpected error occurred: {e}")