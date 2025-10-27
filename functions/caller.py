from google.genai import types

# Import all our tool functions
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file

# Map function names to the actual functions
FUNCTION_MAP = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file,
}

# The working directory for our agent
WORKING_DIRECTORY = "./calculator"

def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    function_args = function_call_part.args

    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    if function_name not in FUNCTION_MAP:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    # Get the actual function from our map
    selected_function = FUNCTION_MAP[function_name]

    # Manually inject the working_directory argument
    function_args["working_directory"] = WORKING_DIRECTORY

    # Call the function with the provided arguments
    try:
        # The ** operator unpacks the dictionary into keyword arguments
        function_result = selected_function(**function_args)
    except Exception as e:
        function_result = f"Error executing function {function_name}: {e}"
        if verbose:
            print(f"-> Error: {function_result}")

    # Return the result in the format the Gemini API expects
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )
