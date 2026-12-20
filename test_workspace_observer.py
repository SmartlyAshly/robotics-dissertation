
from perception.workspace_observer import observe_workspace

print("Starting workspace observation...\n")

result = observe_workspace()

print("\n========== OBSERVATION RESULT ==========")
print("Result:", result)
print("Result type:", type(result))

if isinstance(result, dict):
    for key, value in result.items():
        print(f"{key}: {value}")
