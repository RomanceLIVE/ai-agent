import os
import subprocess
import sys

def run_python_file(working_directory, file_path, args=[]):
    try:
        # Create full path and validate it's within the working directory
        full_path = os.path.join(working_directory, file_path)
        abs_full_path = os.path.abspath(full_path)
        abs_working_dir = os.path.abspath(working_directory)

        if not abs_full_path.startswith(abs_working_dir):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.exists(abs_full_path):
            return f'Error: File "{file_path}" not found.'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'

        # The command to execute: python3 file_path arg1 arg2 ...
        # Use sys.executable to ensure we're using the same python interpreter
        # that is running our agent.
        command = [sys.executable, abs_full_path] + args
        
        # Execute the command
        completed_process = subprocess.run(
            command,
            cwd=abs_working_dir,
            capture_output=True,
            text=True,
            timeout=30
        )

        output_lines = []
        if completed_process.stdout:
            output_lines.append(f"STDOUT:\n{completed_process.stdout.strip()}")
        
        if completed_process.stderr:
            output_lines.append(f"STDERR:\n{completed_process.stderr.strip()}")

        if completed_process.returncode != 0:
            output_lines.append(f"Process exited with code {completed_process.returncode}")

        if not output_lines:
            return "No output produced."

        return "\n".join(output_lines)

    except subprocess.TimeoutExpired:
        return f"Error: Execution timed out after 30 seconds."
    except Exception as e:
        return f"Error: executing Python file: {e}"

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional command-line arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path of the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="A list of command-line arguments to pass to the script.",
            ),
        },
        required=["file_path"],
    ),
)
