import os
from config import MAX_FILE_CHARS
from google.genai import types

def get_file_content(working_directory, file_path):
    """
    Reads the content of a file, ensuring it's within the working directory
    and truncating it if it's too long.
    """
    try:
        # Create the full path and resolve to absolute paths for security
        full_path = os.path.join(working_directory, file_path)
        abs_working_dir = os.path.abspath(working_directory)
        abs_full_path = os.path.abspath(full_path)

        # Security check: Ensure the file is within the working directory
        if not abs_full_path.startswith(abs_working_dir):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        # Check if the path is a file
        if not os.path.isfile(abs_full_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        # Read and truncate the file content
        with open(abs_full_path, "r", encoding="utf-8") as f:
            content = f.read(MAX_FILE_CHARS + 1)
        
        if len(content) > MAX_FILE_CHARS:
            truncated_content = content[:MAX_FILE_CHARS]
            return truncated_content + f'\n[...File "{file_path}" truncated at {MAX_FILE_CHARS} characters]'
        else:
            return content

    except Exception as e:
        return f"Error: {e}"
    


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the content of a specified file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file, relative to the working directory."
            ),
        },
        required=["file_path"],
    ),
)