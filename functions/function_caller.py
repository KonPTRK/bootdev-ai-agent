from google.genai import types

# Import all the tool functions
from .get_files_info import get_files_info
from .get_file_content import get_file_content
from .write_file import write_file
from .run_python_file import run_python_file

# Map the function names to the actual functions
function_map = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file,
}

def call_function(function_call, verbose=False):
    function_name = function_call.name
    function_args = dict(function_call.args)

    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    if function_name in function_map:
        # Add the hardcoded working directory
        function_args["working_directory"] = "./calculator"
        
        # Get the function from the map and call it
        function_to_call = function_map[function_name]
        result = function_to_call(**function_args)

        # Format the result to be sent back to the AI
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": result},
                )
            ],
        )
    else:
        # Handle the case where the AI hallucinates a function name
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )