import asyncio
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai.types import Content, Part

# Import configuration

# Import the orchestrator
from Agents.planner.agent import planner_agent


async def main():
    print("Initializing FMCG Enterprise Intelligence Co-Pilot...")

    # 1. Initialize variables
    session_service = InMemorySessionService()
    session_id = "fmcg_test_session_001"
    app_name = "fmcg_copilot"
    user_id = "cli_user"

    # 2. Create session with empty state (populated via set_employee_session)
    await session_service.create_session(
        session_id=session_id,
        app_name=app_name,
        user_id=user_id,
        state={},
    )
    print("Session established. Employee authorization will be verified on request.")

    # 3. Initialize the Runner
    runner = Runner(agent=planner_agent, app_name=app_name, session_service=session_service)

    # 4. Multi-turn chat loop
    while True:
        user_query = input("\nWhat can I do for you? (type 'exit' to quit): ").strip()
        if not user_query:
            continue
        if user_query.lower() in ("exit", "quit"):
            print("Exiting FMCG Co-Pilot.")
            break

        structured_message = Content(role="user", parts=[Part.from_text(text=user_query)])

        print(f"\n[USER QUERY]: {user_query}")
        print("Routing to planner_agent...\n")

        try:
            print("\n================ SYSTEM EXECUTION ================")
            async for event in runner.run_async(
                session_id=session_id,
                user_id=user_id,
                new_message=structured_message,
            ):
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            agent_name = event.author.replace("_", " ").title()
                            print(f"\n[{agent_name}]:\n{part.text.strip()}")
            print("\n==================================================")
        except Exception as e:
            print(f"\n[ERROR ENCOUNTERED]: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())