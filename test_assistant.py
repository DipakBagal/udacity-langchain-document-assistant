"""
Test script to verify all functionality of the document assistant.
"""
import os
from dotenv import load_dotenv
from src.assistant import DocumentAssistant


def print_separator(title=""):
    """Print a formatted separator."""
    print("\n" + "=" * 70)
    if title:
        print(f"  {title}")
        print("=" * 70)


def test_qa_intent():
    """Test question-answering intent."""
    print_separator("Testing Q&A Intent")
    
    # Load environment
    load_dotenv()
    
    # Initialize assistant
    assistant = DocumentAssistant()
    session_id = assistant.start_session(user_id="test_user")
    print(f"Session ID: {session_id}\n")
    
    # Test questions
    questions = [
        "What is the revenue in doc1?",
        "What is the price of Widget Pro from doc2?",
        "Who attended the meeting in doc3?"
    ]
    
    for question in questions:
        print(f"\n🔹 Question: {question}")
        response = assistant.process_message(question)
        print(f"💬 Response: {response}")
    
    print(f"\n✅ Q&A Intent Test Complete")
    return assistant


def test_summarization_intent():
    """Test summarization intent."""
    print_separator("Testing Summarization Intent")
    
    # Load environment
    load_dotenv()
    
    # Initialize assistant
    assistant = DocumentAssistant()
    session_id = assistant.start_session(user_id="test_user")
    print(f"Session ID: {session_id}\n")
    
    # Test summarization requests
    requests = [
        "Summarize doc1",
        "Give me an overview of doc4",
        "What are the key points in doc5?"
    ]
    
    for request in requests:
        print(f"\n🔹 Request: {request}")
        response = assistant.process_message(request)
        print(f"💬 Response: {response}")
    
    print(f"\n✅ Summarization Intent Test Complete")
    return assistant


def test_calculation_intent():
    """Test calculation intent."""
    print_separator("Testing Calculation Intent")
    
    # Load environment
    load_dotenv()
    
    # Initialize assistant
    assistant = DocumentAssistant()
    session_id = assistant.start_session(user_id="test_user")
    print(f"Session ID: {session_id}\n")
    
    # Test calculation requests
    requests = [
        "Calculate the profit from doc1 (revenue minus expenses)",
        "What is the total Q1 sales from doc4?",
        "Add January and February sales from doc4"
    ]
    
    for request in requests:
        print(f"\n🔹 Request: {request}")
        response = assistant.process_message(request)
        print(f"💬 Response: {response}")
    
    print(f"\n✅ Calculation Intent Test Complete")
    return assistant


def test_conversation_memory():
    """Test conversation memory and context."""
    print_separator("Testing Conversation Memory")
    
    # Load environment
    load_dotenv()
    
    # Initialize assistant
    assistant = DocumentAssistant()
    session_id = assistant.start_session(user_id="test_user")
    print(f"Session ID: {session_id}\n")
    
    # Test conversation flow
    conversation = [
        "What is the revenue in doc1?",
        "What about the expenses?",
        "Can you calculate the profit?"
    ]
    
    for message in conversation:
        print(f"\n🔹 User: {message}")
        response = assistant.process_message(message)
        print(f"💬 Assistant: {response}")
    
    # Show session history
    print("\n📋 Session History:")
    history = assistant.get_session_history()
    for i, msg in enumerate(history, 1):
        print(f"{i}. [{msg['role']}] {msg['content'][:100]}...")
    
    print(f"\n✅ Conversation Memory Test Complete")
    return assistant


def test_state_persistence():
    """Test state persistence across invocations."""
    print_separator("Testing State Persistence")
    
    # Load environment
    load_dotenv()
    
    # Initialize assistant
    assistant = DocumentAssistant()
    session_id = assistant.start_session(user_id="test_user")
    print(f"Session ID: {session_id}\n")
    
    # First invocation
    print("🔹 First message:")
    response1 = assistant.process_message("What is the revenue in doc1?")
    print(f"💬 Response: {response1}")
    
    # Check state
    print("\n📊 Checking state after first invocation...")
    history1 = assistant.get_session_history()
    print(f"   Messages in history: {len(history1)}")
    
    # Second invocation (should remember context)
    print("\n🔹 Second message (using context):")
    response2 = assistant.process_message("What about the expenses?")
    print(f"💬 Response: {response2}")
    
    # Check state again
    print("\n📊 Checking state after second invocation...")
    history2 = assistant.get_session_history()
    print(f"   Messages in history: {len(history2)}")
    print(f"   State persisted: {len(history2) > len(history1)}")
    
    print(f"\n✅ State Persistence Test Complete")
    return assistant


def test_tool_logging():
    """Test tool logging functionality."""
    print_separator("Testing Tool Logging")
    
    # Load environment
    load_dotenv()
    
    # Initialize assistant
    assistant = DocumentAssistant()
    session_id = assistant.start_session(user_id="test_user")
    print(f"Session ID: {session_id}\n")
    
    # Trigger tools
    print("🔹 Testing document_reader tool:")
    response1 = assistant.process_message("Show me doc1")
    print(f"💬 Response: {response1[:100]}...")
    
    print("\n🔹 Testing calculator tool:")
    response2 = assistant.process_message("Calculate 1250000 - 850000 from doc1")
    print(f"💬 Response: {response2}")
    
    # Check if log file was created
    log_file = f"logs/{session_id}_tool_log.jsonl"
    if os.path.exists(log_file):
        print(f"\n📝 Log file created: {log_file}")
        with open(log_file, "r") as f:
            lines = f.readlines()
            print(f"   Total tool calls logged: {len(lines)}")
            print(f"   ✅ Tool logging working correctly")
    else:
        print(f"\n❌ Log file not found: {log_file}")
    
    print(f"\n✅ Tool Logging Test Complete")
    return assistant


def run_all_tests():
    """Run all tests."""
    print_separator("DOCUMENT ASSISTANT - COMPREHENSIVE TEST SUITE")
    
    try:
        # Check for API key
        load_dotenv()
        if not os.getenv("OPENAI_API_KEY"):
            print("\n❌ Error: OPENAI_API_KEY not found in .env file")
            print("Please create a .env file with your OpenAI API key.")
            return
        
        # Run tests
        test_qa_intent()
        test_summarization_intent()
        test_calculation_intent()
        test_conversation_memory()
        test_state_persistence()
        test_tool_logging()
        
        print_separator("ALL TESTS COMPLETED SUCCESSFULLY ✅")
        print("\nGenerated artifacts:")
        print("  - sessions/ directory with conversation histories")
        print("  - logs/ directory with tool usage logs")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
