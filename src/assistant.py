"""
Main document assistant implementation.
"""
import os
import json
from datetime import datetime
from typing import Optional
from langchain_openai import ChatOpenAI

from .agent import create_workflow, AgentState
from .tools import get_available_tools


class Session:
    """Manages conversation sessions."""
    
    def __init__(self, session_id: str, user_id: str = "default"):
        self.session_id = session_id
        self.user_id = user_id
        self.created_at = datetime.now()
        self.messages = []
        
    def save(self, directory: str = "sessions"):
        """Save session to disk."""
        os.makedirs(directory, exist_ok=True)
        filepath = os.path.join(directory, f"{self.session_id}.json")
        
        session_data = {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat(),
            "messages": [
                {
                    "role": msg.get("role", "unknown"),
                    "content": msg.get("content", ""),
                    "timestamp": msg.get("timestamp", "")
                }
                for msg in self.messages
            ]
        }
        
        with open(filepath, "w") as f:
            json.dump(session_data, f, indent=2)
    
    @classmethod
    def load(cls, session_id: str, directory: str = "sessions"):
        """Load session from disk."""
        filepath = os.path.join(directory, f"{session_id}.json")
        
        if not os.path.exists(filepath):
            return None
        
        with open(filepath, "r") as f:
            data = json.load(f)
        
        session = cls(data["session_id"], data["user_id"])
        session.created_at = datetime.fromisoformat(data["created_at"])
        session.messages = data["messages"]
        
        return session


class DocumentAssistant:
    """
    Main document assistant class.
    
    This class manages the LangGraph workflow, handles sessions,
    and processes user messages.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4.1-mini-2025-04-14",
        temperature: float = 0.7
    ):
        """
        Initialize the document assistant.
        
        Args:
            api_key: OpenAI API key (if None, reads from environment)
            model: LLM model to use
            temperature: LLM temperature setting
        """
        # Initialize LLM
        self.llm = ChatOpenAI(
            api_key=api_key or os.getenv("OPENAI_API_KEY"),
            model=model,
            temperature=temperature
        )
        
        # Create workflow
        self.workflow = create_workflow()
        
        # Current session
        self.current_session: Optional[Session] = None
        
    def start_session(self, user_id: str = "default") -> str:
        """
        Start a new conversation session.
        
        Args:
            user_id: User identifier
            
        Returns:
            Session ID
        """
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.current_session = Session(session_id, user_id)
        return session_id
    
    def load_session(self, session_id: str) -> bool:
        """
        Load an existing session.
        
        Args:
            session_id: Session to load
            
        Returns:
            True if session loaded successfully
        """
        session = Session.load(session_id)
        if session:
            self.current_session = session
            return True
        return False
    
    def process_message(self, user_input: str) -> str:
        """
        Process a user message through the agent workflow.
        
        Args:
            user_input: User's message
            
        Returns:
            Agent's response
        """
        # Ensure we have a session
        if not self.current_session:
            self.start_session()
        
        # Get tools for this session
        tools = get_available_tools(self.current_session.session_id)
        
        # Create initial state
        initial_state: AgentState = {
            "user_input": user_input,
            "messages": [],
            "intent": None,
            "next_step": None,
            "conversation_summary": None,
            "active_documents": [],
            "current_response": None,
            "tools_used": [],
            "session_id": self.current_session.session_id,
            "user_id": self.current_session.user_id,
            "actions_taken": []
        }
        
        # Create config with proper values (Task 2.6)
        config = {
            "configurable": {
                "thread_id": self.current_session.session_id,  # Set thread_id for state persistence
                "llm": self.llm,  # Set LLM instance
                "tools": tools  # Set tools
            }
        }
        
        # Run workflow
        result = self.workflow.invoke(initial_state, config)
        
        # Get response
        response = result.get("current_response", "I'm sorry, I couldn't process that request.")
        
        # Save to session history
        self.current_session.messages.append({
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now().isoformat()
        })
        self.current_session.messages.append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat(),
            "intent": result.get("intent").intent_type if result.get("intent") else "unknown",
            "actions_taken": result.get("actions_taken", []),
            "tools_used": result.get("tools_used", [])
        })
        
        # Save session to disk
        self.current_session.save()
        
        return response
    
    def get_session_history(self) -> list:
        """Get current session message history."""
        if not self.current_session:
            return []
        return self.current_session.messages
    
    def get_workflow_state(self) -> dict:
        """Get current workflow state for debugging."""
        if not self.current_session:
            return {}
        
        config = {
            "configurable": {
                "thread_id": self.current_session.session_id
            }
        }
        
        # Get state snapshot
        try:
            state = self.workflow.get_state(config)
            return state
        except:
            return {}
