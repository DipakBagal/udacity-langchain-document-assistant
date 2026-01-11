"""
LangGraph agent workflow implementation.
"""
import operator
from typing import Annotated, TypedDict, List, Optional
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langchain_core.runnables import RunnableConfig

from .schemas import (
    UserIntent, 
    AnswerResponse, 
    SummarizationResponse, 
    CalculationResponse,
    ConversationSummary
)
from .prompts import (
    get_intent_classification_prompt,
    get_chat_prompt_template,
    get_memory_update_prompt
)


class AgentState(TypedDict):
    """
    State object that flows through the agent workflow.
    
    This state maintains all the context needed for processing user requests,
    including conversation history, current intent, and intermediate results.
    """
    user_input: str
    messages: Annotated[List[BaseMessage], "The conversation messages"]
    intent: Optional[UserIntent]
    next_step: Optional[str]
    conversation_summary: Optional[str]
    active_documents: List[str]
    current_response: Optional[str]
    tools_used: List[str]
    session_id: str
    user_id: str
    actions_taken: Annotated[List[str], operator.add]  # Task 2.6: Add reducer to accumulate actions


def classify_intent(state: AgentState, config: RunnableConfig) -> AgentState:
    """
    Classify user intent to route to appropriate agent.
    
    This is the first node in the graph. It analyzes the user's input
    and conversation history to determine what type of request it is.
    
    Args:
        state: Current agent state
        config: Configuration including LLM and tools
        
    Returns:
        Updated state with intent classification and next step
    """
    # Extract LLM from config
    llm = config["configurable"]["llm"]
    
    # Configure LLM to use structured output with UserIntent schema
    structured_llm = llm.with_structured_output(UserIntent)
    
    # Get the intent classification prompt
    prompt_template = get_intent_classification_prompt()
    
    # Format conversation history
    conversation_history = "\n".join([
        f"{msg.type}: {msg.content}" 
        for msg in state.get("messages", [])[-5:]  # Last 5 messages for context
    ]) or "No previous conversation"
    
    # Format the prompt with user input and conversation history
    prompt = prompt_template.format(
        user_input=state["user_input"],
        conversation_history=conversation_history
    )
    
    # Invoke the LLM to classify intent
    intent = structured_llm.invoke(prompt)
    
    # Determine next step based on classified intent
    if intent.intent_type == "qa":
        next_step = "qa_agent"
    elif intent.intent_type == "summarization":
        next_step = "summarization_agent"
    elif intent.intent_type == "calculation":
        next_step = "calculation_agent"
    else:
        next_step = "qa_agent"  # Default to QA agent
    
    # Update and return state
    return {
        **state,
        "intent": intent,
        "next_step": next_step,
        "actions_taken": ["classify_intent"]
    }


def qa_agent(state: AgentState, config: RunnableConfig) -> AgentState:
    """
    Question-answering agent that retrieves and answers questions.
    
    Args:
        state: Current agent state
        config: Configuration including LLM and tools
        
    Returns:
        Updated state with QA response
    """
    # Extract LLM and tools from config
    llm = config["configurable"]["llm"]
    tools = config["configurable"]["tools"]
    
    # Bind tools to LLM
    llm_with_tools = llm.bind_tools(tools)
    
    # Configure for structured output
    structured_llm = llm_with_tools.with_structured_output(AnswerResponse)
    
    # Get the appropriate prompt template
    prompt_template = get_chat_prompt_template("qa")
    
    # Create messages list with current user input
    messages = list(state.get("messages", []))
    messages.append(HumanMessage(content=state["user_input"]))
    
    # Format prompt
    prompt = prompt_template.invoke({"messages": messages})
    
    # Invoke LLM
    response = structured_llm.invoke(prompt)
    
    # Update state
    return {
        **state,
        "current_response": response.answer,
        "active_documents": response.sources,
        "tools_used": ["document_reader"],
        "messages": messages + [AIMessage(content=response.answer)],
        "next_step": "update_memory",
        "actions_taken": ["qa_agent"]
    }


def summarization_agent(state: AgentState, config: RunnableConfig) -> AgentState:
    """
    Summarization agent that creates document summaries.
    
    Args:
        state: Current agent state
        config: Configuration including LLM and tools
        
    Returns:
        Updated state with summarization response
    """
    # Extract LLM and tools from config
    llm = config["configurable"]["llm"]
    tools = config["configurable"]["tools"]
    
    # Bind tools to LLM
    llm_with_tools = llm.bind_tools(tools)
    
    # Configure for structured output
    structured_llm = llm_with_tools.with_structured_output(SummarizationResponse)
    
    # Get the appropriate prompt template
    prompt_template = get_chat_prompt_template("summarization")
    
    # Create messages list with current user input
    messages = list(state.get("messages", []))
    messages.append(HumanMessage(content=state["user_input"]))
    
    # Format prompt
    prompt = prompt_template.invoke({"messages": messages})
    
    # Invoke LLM
    response = structured_llm.invoke(prompt)
    
    # Update state
    return {
        **state,
        "current_response": response.summary,
        "active_documents": response.sources,
        "tools_used": ["document_reader"],
        "messages": messages + [AIMessage(content=response.summary)],
        "next_step": "update_memory",
        "actions_taken": ["summarization_agent"]
    }


def calculation_agent(state: AgentState, config: RunnableConfig) -> AgentState:
    """
    Calculation agent that performs mathematical operations on document data.
    
    Args:
        state: Current agent state
        config: Configuration including LLM and tools
        
    Returns:
        Updated state with calculation response
    """
    # Extract LLM and tools from config
    llm = config["configurable"]["llm"]
    tools = config["configurable"]["tools"]
    
    # Bind tools to LLM
    llm_with_tools = llm.bind_tools(tools)
    
    # Configure for structured output
    structured_llm = llm_with_tools.with_structured_output(CalculationResponse)
    
    # Get the appropriate prompt template
    prompt_template = get_chat_prompt_template("calculation")
    
    # Create messages list with current user input
    messages = list(state.get("messages", []))
    messages.append(HumanMessage(content=state["user_input"]))
    
    # Format prompt
    prompt = prompt_template.invoke({"messages": messages})
    
    # Invoke LLM
    response = structured_llm.invoke(prompt)
    
    # Update state
    return {
        **state,
        "current_response": response.result,
        "active_documents": response.sources,
        "tools_used": ["document_reader", "calculator"],
        "messages": messages + [AIMessage(content=f"Calculation: {response.calculation}\nResult: {response.result}")],
        "next_step": "update_memory",
        "actions_taken": ["calculation_agent"]
    }


def update_memory(state: AgentState, config: RunnableConfig) -> AgentState:
    """
    Update conversation memory and context.
    
    This node maintains conversation context by summarizing recent
    interactions and tracking document references.
    
    Args:
        state: Current agent state
        config: Configuration including LLM
        
    Returns:
        Updated state with memory updates
    """
    # Extract LLM from config
    llm = config["configurable"]["llm"]
    
    # Configure for structured output
    structured_llm = llm.with_structured_output(ConversationSummary)
    
    # Get memory update prompt
    prompt_template = get_memory_update_prompt()
    
    # Format messages for summary
    messages_text = "\n".join([
        f"{msg.type}: {msg.content}" 
        for msg in state.get("messages", [])[-10:]  # Last 10 messages
    ])
    
    # Format prompt
    prompt = prompt_template.format(messages=messages_text)
    
    # Invoke LLM to get summary
    summary = structured_llm.invoke(prompt)
    
    # Update state
    return {
        **state,
        "conversation_summary": summary.summary,
        "active_documents": list(set(state.get("active_documents", []) + summary.document_references)),
        "next_step": END,
        "actions_taken": ["update_memory"]
    }


def route_intent(state: AgentState) -> str:
    """
    Router function to direct flow based on intent.
    
    Args:
        state: Current agent state
        
    Returns:
        Name of next node to execute
    """
    return state.get("next_step", "qa_agent")


def create_workflow():
    """
    Create the complete LangGraph workflow.
    
    This function builds the agent graph with all nodes and edges,
    defining how requests flow through the system.
    
    Returns:
        Compiled workflow with checkpoint saver
    """
    # Create state graph
    workflow = StateGraph(AgentState)
    
    # Add all agent nodes
    workflow.add_node("classify_intent", classify_intent)
    workflow.add_node("qa_agent", qa_agent)
    workflow.add_node("summarization_agent", summarization_agent)
    workflow.add_node("calculation_agent", calculation_agent)
    workflow.add_node("update_memory", update_memory)
    
    # Set entry point
    workflow.set_entry_point("classify_intent")
    
    # Add conditional edges from intent classifier to appropriate agent
    workflow.add_conditional_edges(
        "classify_intent",
        route_intent,
        {
            "qa_agent": "qa_agent",
            "summarization_agent": "summarization_agent",
            "calculation_agent": "calculation_agent"
        }
    )
    
    # Add edges from each agent to update_memory
    workflow.add_edge("qa_agent", "update_memory")
    workflow.add_edge("summarization_agent", "update_memory")
    workflow.add_edge("calculation_agent", "update_memory")
    
    # Add edge from update_memory to END
    workflow.add_edge("update_memory", END)
    
    # Compile with checkpointer for state persistence (Task 2.6)
    checkpointer = MemorySaver()
    compiled_workflow = workflow.compile(checkpointer=checkpointer)
    
    return compiled_workflow
