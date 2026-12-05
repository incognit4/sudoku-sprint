import sys

expected = "726184953148539276593762418487913625265478391931256847872341569314695782659827134"
lines = sys.stdin.read().splitlines()
if len(lines) != 1 or len(lines[0]) != 81:
    sys.exit("Expected one line of 81 digits.")
for i, (actual, correct) in enumerate(zip(lines[0], expected)):
    if actual != correct:
        sys.exit(f"Mismatch at row {i // 9 + 1}, column {i % 9 + 1}.")
print("Sample passed.")
