import asyncio
from agent import run_research


async def main():
    print("=== AI RESEARCH SCOUT ===")
    print("Type 'exit' to quit.\n")

    while True:
        request = input("Research request: ").strip()

        if request.lower() == "exit":
            break

        if not request:
            continue

        try:
            result = await run_research(request)

            print("\n--- RESULT ---")
            print(result.model_dump_json(indent=2))

        except Exception as exc:
            print(f"Agent error: {exc}")

        print()


if __name__ == "__main__":
    asyncio.run(main())
