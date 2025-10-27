import os
from config import MAX_CHARS

def get_file_content(working_directory, file_path):
    try:
        # Create full path and validate it's within the working directory
        full_path = os.path.join(working_directory, file_path)
        abs_full_path = os.path.abspath(full_path)
        abs_working_dir = os.path.abspath(working_directory)

        if not abs_full_path.startswith(abs_working_dir):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        # Check if it's a file
        if not os.path.isfile(abs_full_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        # Read the file with truncation
        with open(abs_full_path, "r", encoding='utf-8', errors='ignore') as f:
            content = f.read(MAX_CHARS + 1)
        
        if len(content) > MAX_CHARS:
            truncated_content = content[:MAX_CHARS]
            return truncated_content + f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        
        return content

    except Exception as e:
        return f"Error: {str(e)}"

from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the content of a specified file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read, relative to the working directory.",
            ),
        },
        required=["file_path"],
    ),
)
