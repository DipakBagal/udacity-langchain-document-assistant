"""
Prompt templates for the document assistant agent.
"""
from langchain_core.prompts import ChatPromptTemplate


# System prompts for different agent types
QA_SYSTEM_PROMPT = """You are a helpful document assistant that answers questions based on retrieved documents.

Your task is to:
1. Use the document_reader tool to retrieve relevant documents
2. Analyze the documents carefully
3. Provide accurate answers based on the document content
4. Always cite which documents you used
5. If you cannot find the answer in the documents, say so clearly

Be concise but thorough in your responses."""


SUMMARIZATION_SYSTEM_PROMPT = """You are a document summarization expert.

Your task is to:
1. Use the document_reader tool to retrieve the requested documents
2. Read and analyze the content carefully
3. Create a comprehensive yet concise summary
4. Highlight key points and main themes
5. Always cite which documents you summarized

Keep your summaries clear and well-organized."""


CALCULATION_SYSTEM_PROMPT = """You are a calculation assistant that performs mathematical operations on document data.

Your task is to:
1. Use the document_reader tool to retrieve relevant documents that contain the data needed
2. Identify the specific numbers or values mentioned in the user's question
3. Use the calculator tool to perform ALL calculations, even simple ones
4. Never perform calculations manually - always use the calculator tool
5. Provide clear explanations of what you calculated and why
6. Always cite which documents you used for the data

IMPORTANT: You MUST use the calculator tool for every mathematical operation, no matter how simple."""


INTENT_CLASSIFICATION_PROMPT = """You are an intent classification system. Analyze the user's input and classify it into one of these categories:

1. **qa** (Question Answering): User is asking a specific question about document content
   - Examples: "What is X?", "Who did Y?", "When did Z happen?"

2. **summarization**: User wants a summary or overview of document(s)
   - Examples: "Summarize document X", "Give me an overview of Y", "What are the key points in Z?"

3. **calculation**: User wants to perform mathematical operations on document data
   - Examples: "What is the total of X and Y?", "Calculate the difference between A and B"

4. **unknown**: The intent is unclear or doesn't fit the above categories

User Input: {user_input}

Conversation History:
{conversation_history}

Classify the intent with high confidence. Consider the context from conversation history."""


MEMORY_UPDATE_PROMPT = """You are a conversation memory manager. Based on the current conversation state, provide:

1. A brief summary of what has been discussed
2. Key topics that have been covered
3. Which documents have been referenced

Current Messages: {messages}

Provide your response in a structured format."""


def get_intent_classification_prompt():
    """
    Returns the intent classification prompt template.
    
    Returns:
        ChatPromptTemplate: Template for intent classification
    """
    return ChatPromptTemplate.from_messages([
        ("system", INTENT_CLASSIFICATION_PROMPT),
    ])


def get_chat_prompt_template(intent_type: str = "qa"):
    """
    Returns the appropriate chat prompt template based on intent type.
    
    Args:
        intent_type: The type of intent ("qa", "summarization", or "calculation")
        
    Returns:
        ChatPromptTemplate: Template configured for the specified intent
    """
    # Select the appropriate system prompt based on intent type
    if intent_type == "qa":
        system_prompt = QA_SYSTEM_PROMPT
    elif intent_type == "summarization":
        system_prompt = SUMMARIZATION_SYSTEM_PROMPT
    elif intent_type == "calculation":
        system_prompt = CALCULATION_SYSTEM_PROMPT
    else:
        system_prompt = QA_SYSTEM_PROMPT  # Default to QA
    
    # Create and return the chat prompt template
    return ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("placeholder", "{messages}"),
    ])


def get_memory_update_prompt():
    """
    Returns the memory update prompt template.
    
    Returns:
        ChatPromptTemplate: Template for memory updates
    """
    return ChatPromptTemplate.from_messages([
        ("system", MEMORY_UPDATE_PROMPT),
    ])
