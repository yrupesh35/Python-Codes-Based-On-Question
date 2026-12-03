import sys


lines = sys.stdin.read().splitlines()
result = "\n".join(line.strip().title() for line in lines if line.strip())

if result:
    print(result)
