"""
Main entry point for the document assistant.
"""
import os
from dotenv import load_dotenv
from src.assistant import DocumentAssistant


def main():
    """Main function to run the document assistant."""
    # Load environment variables
    load_dotenv()
    
    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY not found in environment variables.")
        print("Please create a .env file with your OpenAI API key.")
        return
    
    # Initialize assistant
    print("Initializing Document Assistant...")
    assistant = DocumentAssistant(api_key=api_key)
    
    # Start session
    session_id = assistant.start_session()
    print(f"Started new session: {session_id}")
    print("\nDocument Assistant ready! Type 'quit' or 'exit' to end the session.")
    print("=" * 60)
    
    # Main interaction loop
    while True:
        try:
            # Get user input
            user_input = input("\nYou: ").strip()
            
            # Check for exit commands
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("\nThank you for using Document Assistant!")
                print(f"Session saved as: {session_id}")
                break
            
            # Skip empty inputs
            if not user_input:
                continue
            
            # Process message
            print("\nAssistant: ", end="", flush=True)
            response = assistant.process_message(user_input)
            print(response)
            
        except KeyboardInterrupt:
            print("\n\nSession interrupted. Saving...")
            print(f"Session saved as: {session_id}")
            break
        except Exception as e:
            print(f"\nError: {str(e)}")
            print("Please try again or type 'quit' to exit.")


if __name__ == "__main__":
    main()
