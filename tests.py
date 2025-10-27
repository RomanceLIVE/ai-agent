from functions.run_python_file import run_python_file

print("--- Running main.py with no args ---")
print(run_python_file("calculator", "main.py"))
print("\n" + "="*50 + "\n")

print("--- Running main.py with args '3 + 5' ---")
print(run_python_file("calculator", "main.py", ["3 + 5"]))
print("\n" + "="*50 + "\n")

print("--- Running tests.py ---")
print(run_python_file("calculator", "tests.py"))
print("\n" + "="*50 + "\n")

print("--- Running file outside working directory ---")
print(run_python_file("calculator", "../main.py"))
print("\n" + "="*50 + "\n")

print("--- Running non-existent file ---")
print(run_python_file("calculator", "nonexistent.py"))
print("\n" + "="*50 + "\n")

print("--- Running non-python file ---")
print(run_python_file("calculator", "lorem.txt"))
print("\n" + "="*50 + "\n")
