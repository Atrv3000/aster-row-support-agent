from app.agent import SupportAgent
from app.config import GEMINI_API_KEY, GEMINI_MODEL


agent = SupportAgent(
    api_key=GEMINI_API_KEY,
    model=GEMINI_MODEL,
)

print("Aster & Row Support Agent")
print("Type 'exit' to quit.")

while True:
    message = input("\nYou: ").strip()

    if message.lower() == "exit":
        break

    if not message:
        continue

    answer = agent.handle(message)

    print(f"\nAgent: {answer}")