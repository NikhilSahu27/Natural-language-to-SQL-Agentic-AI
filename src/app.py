import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.memory import ConversationMemory
from src.graph import build_graph


def display_session_history(graph, config):
    """Fetches and displays the saved conversation history for the given thread_id."""
    state = graph.get_state(config)

    if state and state.values and state.values.get("context"):
        print("\n" + "=" * 60)
        print("📜 RESUMING PREVIOUS CONVERSATION HISTORY:")
        print("=" * 60)
        print(state.values["context"])
        print("=" * 60 + "\n")
    else:
        print("\nℹ️ No prior conversation history found for this session.\n")


def main():
    print("=" * 60)
    print("   Retail Natural Language SQL Agent (LangGraph & SQLite)")
    print("=" * 60)

    # Initialize Memory Manager
    memory_manager = ConversationMemory()
    existing_sessions = memory_manager.list_sessions()

    # Session Selection Menu
    if existing_sessions:
        print("\nExisting Saved Sessions Found:")
        for idx, sess in enumerate(existing_sessions, 1):
            print(f"  [{idx}] {sess}")
        print("  [0] Start a NEW session")

        choice = input(
            "\nSelect a session number or press Enter for a new session > "
        ).strip()

        if choice.isdigit() and 0 < int(choice) <= len(existing_sessions):
            selected_thread_id = existing_sessions[int(choice) - 1]
            memory_manager = ConversationMemory(thread_id=selected_thread_id)
            print(f"\n--> Loaded Session: {memory_manager.thread_id}")
        else:
            custom_name = input(
                "Enter a custom session name (or press Enter for default): "
            ).strip()
            if custom_name:
                # Sanitize custom name
                clean_name = "".join(
                    c if c.isalnum() or c in "_-" else "_" for c in custom_name
                )
                memory_manager = ConversationMemory(thread_id=f"Session_{clean_name}")
            print(f"\n--> Started New Session: {memory_manager.thread_id}")
    else:
        print(f"\n--> Started New Session: {memory_manager.thread_id}")

    # Build Graph with Checkpointer
    checkpointer = memory_manager.get_checkpointer()
    graph = build_graph(checkpointer)
    config = memory_manager.get_config()

    # Display History if Continuing an Existing Session
    display_session_history(graph, config)

    print("Type your questions below. Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            user_input = input(f"[{memory_manager.thread_id}] User Question > ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "quit"]:
                print(f"Exiting session '{memory_manager.thread_id}'. Goodbye!")
                break

            initial_state = {
                "question": user_input,
                "sql": "",
                "rows": [],
                "answer": "",
                "error": "",
                "attempts": 0,
            }

            result = graph.invoke(initial_state, config=config)

            print("-" * 50 + "\n")

        except KeyboardInterrupt:
            print("\nSession interrupted. Exiting.")
            break
        except Exception as e:
            print(f"\nSystem Error: {e}\n")


if __name__ == "__main__":
    main()
