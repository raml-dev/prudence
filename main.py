import asyncio
import argparse
import os
from google.adk.runners import InMemoryRunner
from google.adk.sessions import InMemorySessionService
from agent.agent import root_agent

async def main():
    parser = argparse.ArgumentParser(description="Prudence: AI Code Reviewer (ADK V2)")
    parser.add_argument("pr_number", type=int, help="The pull request number to analyze.")
    args = parser.parse_args()

    # ADK uses a Runner to execute agents
    session_service = InMemorySessionService()
    runner = InMemoryRunner(
        agent=root_agent,
        app_name="agent",
        session_service=session_service
    )

    # Initialize a session and set state
    user_id = "cli_user"
    session_id = f"pr_{args.pr_number}"
    await session_service.create_session(app_name="agent", user_id=user_id, session_id=session_id)
    
    # Inject PR number into state
    session = await session_service.get_session(app_name="agent", user_id=user_id, session_id=session_id)
    session.state["pr_number"] = args.pr_number

    print(f"🔍 Starting Prudence AI Review for PR #{args.pr_number}...")

    # Run the agent
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=None # We trigger it via state
    ):
        if event.content:
            # ADK events can be strings or more complex structures
            if isinstance(event.content, str):
                print(f"[{event.author}] {event.content}")
            else:
                # Handle types.Content or other objects
                try:
                    text = event.content.parts[0].text
                    print(f"[{event.author}] {text}")
                except:
                    pass

if __name__ == "__main__":
    asyncio.run(main())
