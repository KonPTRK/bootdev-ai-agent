from functions.run_python_file import run_python_file

print("--- Testing main.py with no args ---")
print(run_python_file("calculator", "main.py"))

print("\n--- Testing main.py with args ---")
print(run_python_file("calculator", "main.py", ["3 + 5"]))

print("\n--- Testing tests.py ---")
print(run_python_file("calculator", "tests.py"))

print("\n--- Testing outside working directory ---")
print(run_python_file("calculator", "../main.py"))

print("\n--- Testing non-existent file ---")
print(run_python_file("calculator", "nonexistent.py"))