import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Import all schemas and the caller
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
from functions.caller import call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

model_name = "gemini-2.0-flash-001"
MAX_ITERATIONS = 20

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan and execute it. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons. After executing a function, analyze the result and decide on the next step. If the task is complete, provide a final answer to the user.
"""

# Parse command line arguments
verbose = "--verbose" in sys.argv
args = [arg for arg in sys.argv[1:] if arg != "--verbose"]

if len(args) < 1:
    print("Error: Please provide a prompt as a command line argument")
    exit(1)

user_prompt = " ".join(args)

if verbose:
    print(f"User prompt: {user_prompt}")

client = genai.Client(api_key=api_key)

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ]
)

# WORKAROUND for old library: Combine prompts
combined_prompt = f"{system_prompt}\n\nUSER_REQUEST: {user_prompt}"
messages = [
    types.Content(role="user", parts=[types.Part(text=combined_prompt)]),
]

# The main agent loop
for i in range(MAX_ITERATIONS):
    print(f"--- Iteration {i+1} ---")
    try:
        # API call adapted for version 1.12.1
        response = client.models.generate_content(
            model=model_name,
            contents=messages,
            tools=[available_functions]
        )

        # Add the model's response to the conversation history
        # We assume one candidate for simplicity as is common
        if not response.candidates:
             print("No response from model. Exiting.")
             break
        
        response_content = response.candidates[0].content
        messages.append(response_content)

        # Check if the model returned a final text response
        if not response_content.parts[0].function_call:
            final_text = response_content.parts[0].text
            print(f"Final response:\n{final_text}")
            break

        # If we are here, it's a function call
        function_calls = response_content.parts
        function_responses = []

        for function_call in function_calls:
            function_call_result = call_function(function_call, verbose)
            
            if (not function_call_result.parts 
                or not hasattr(function_call_result.parts[0], 'function_response') 
                or not hasattr(function_call_result.parts[0].function_response, 'response')):
                raise Exception("Invalid function call response")

            if verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
            
            # The API expects a list of responses, one for each call
            function_responses.append(function_call_result.parts[0].function_response)

        # Add the function call results back to the conversation
        messages.append(types.Content(
            role="tool", 
            parts=[types.Part.from_function_response(name=fr.name, response=fr.response) for fr in function_responses]
        ))

    except Exception as e:
        print(f"An error occurred: {e}")
        break

else: # This else belongs to the for loop, runs if loop completes without break
    print(f"Max iterations ({MAX_ITERATIONS}) reached. Exiting.")
