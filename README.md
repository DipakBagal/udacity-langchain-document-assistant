# Document Assistant Project

A LangChain-based document assistant using LangGraph for intelligent document query, summarization, and calculation capabilities.

## Features

- **Intent Classification**: Automatically routes requests to specialized agents
- **Question Answering**: Retrieves and answers questions from documents
- **Summarization**: Creates comprehensive summaries of documents
- **Calculations**: Performs mathematical operations on document data
- **Persistent Memory**: Maintains conversation context across sessions
- **Tool Logging**: Tracks all tool usage for debugging and analysis

## Prerequisites

- Python 3.9+
- OpenAI API key

## Installation

1. Clone or download this project
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file:

```bash
cp .env.example .env
```

4. Edit `.env` and add your OpenAI API key:

```
OPENAI_API_KEY=your_actual_api_key_here
```

## Running the Assistant

```bash
python main.py
```

## Project Structure

```
doc_assistant_project/
├── src/
│   ├── __init__.py
│   ├── schemas.py        # Pydantic models for structured outputs
│   ├── retrieval.py      # Document retrieval system
│   ├── tools.py          # Agent tools (calculator, document reader)
│   ├── prompts.py        # Prompt templates
│   ├── agent.py          # LangGraph workflow
│   └── assistant.py      # Main assistant class
├── sessions/             # Saved conversation sessions
├── logs/                 # Tool usage logs (auto-generated)
├── main.py               # Entry point
├── requirements.txt      # Dependencies
├── .env.example          # Environment template
└── README.md             # This file
```

## Architecture

### Agent Workflow

The LangGraph agent follows this workflow:

```
START
  ↓
classify_intent (analyzes user request)
  ↓
[Conditional Routing based on intent]
  ↓
├─→ qa_agent (questions)
├─→ summarization_agent (summaries)
└─→ calculation_agent (calculations)
  ↓
update_memory (maintains context)
  ↓
END
```

### State Management

The agent uses a typed state object (`AgentState`) that flows through all nodes:

- **user_input**: Current user message
- **messages**: Full conversation history
- **intent**: Classified user intent
- **conversation_summary**: Summary of recent conversation
- **active_documents**: Documents currently being discussed
- **actions_taken**: List of nodes executed (accumulated with `operator.add`)
- **Session management**: Tracks session_id and user_id

### State Persistence

The workflow uses `MemorySaver` (InMemorySaver) as a checkpointer to persist state across invocations. This enables:

- Resuming conversations
- Maintaining context between requests
- Tracking workflow execution history

## Implementation Details

### 1. Schema Implementation (schemas.py)

**AnswerResponse Schema**:
- Fields: question, answer, sources, confidence, timestamp
- Ensures confidence is between 0-1
- Auto-generates timestamps

**UserIntent Schema**:
- Fields: intent_type (qa/summarization/calculation/unknown), confidence, reasoning
- Uses Literal type for type safety
- Confidence validation between 0-1

**Additional Schemas**:
- SummarizationResponse
- CalculationResponse
- ConversationSummary

### 2. Agent Implementation (agent.py)

**Key Functions**:

1. **classify_intent**: 
   - Uses structured output with UserIntent schema
   - Analyzes user input and conversation history
   - Routes to appropriate agent based on classification

2. **qa_agent**:
   - Binds tools to LLM
   - Uses AnswerResponse schema for structured output
   - Retrieves documents and generates answers

3. **summarization_agent**:
   - Similar pattern to qa_agent
   - Uses SummarizationResponse schema
   - Focuses on creating comprehensive summaries

4. **calculation_agent**:
   - Uses calculator tool for ALL mathematical operations
   - Enforces tool usage through prompts
   - Returns CalculationResponse with result and calculation details

5. **update_memory**:
   - Maintains conversation context
   - Tracks active documents
   - Generates conversation summaries

6. **create_workflow**:
   - Builds StateGraph with all nodes
   - Sets up conditional routing
   - Compiles with MemorySaver checkpointer for persistence

**State Reducer**:
The `actions_taken` field uses `operator.add` as a reducer, accumulating all agent node names executed during a turn.

### 3. Prompts (prompts.py)

**System Prompts**:

- **QA_SYSTEM_PROMPT**: Guides question-answering behavior
- **SUMMARIZATION_SYSTEM_PROMPT**: Instructs summarization approach
- **CALCULATION_SYSTEM_PROMPT**: Enforces calculator tool usage for ALL calculations

**Dynamic Prompt Selection**:
The `get_chat_prompt_template()` function selects the appropriate system prompt based on intent type, ensuring context-aware responses.

**Intent Classification Prompt**:
Provides clear categories and examples to help the LLM accurately classify user intents with high confidence.

### 4. Tools (tools.py)

**Calculator Tool**:
- Uses `@tool` decorator for LangChain integration
- Validates expressions for safety (regex pattern matching)
- Evaluates mathematical expressions using Python's `eval()`
- Logs all tool usage with ToolLogger
- Returns string representation of results
- Handles errors gracefully with informative messages

**Document Reader Tool**:
- Retrieves documents by ID from simulated database
- Logs all document accesses
- Returns document content or helpful error messages

**Tool Logger**:
- Creates logs directory automatically
- Stores tool calls in JSONL format per session
- Tracks: timestamp, tool name, inputs, outputs, session_id

### 5. Assistant (assistant.py)

**Session Management**:
- Creates unique session IDs with timestamps
- Saves sessions to JSON files
- Loads previous sessions for continuity

**Message Processing**:
- Sets up proper config with thread_id, llm, and tools
- Invokes workflow with initial state
- Saves conversation history with metadata
- Returns formatted responses

**State Access**:
- Provides methods to inspect workflow state
- Enables debugging and monitoring

## Usage Examples

### Question Answering

```
You: What is the revenue in doc1?
Assistant: Based on doc1 (Annual Report 2023), the revenue is $1,250,000.
```

### Summarization

```
You: Summarize doc2
Assistant: The document describes Widget Pro, a product priced at $299 with a weight of 2.5 kg and dimensions of 30cm x 20cm x 10cm.
```

### Calculation

```
You: What is the total revenue and expenses from doc1?
Assistant: Calculation: 1250000 + 850000
Result: 2100000

The total revenue and expenses from doc1 is $2,100,000.
```

## Key Concepts

### 1. Structured Output
All agent responses use Pydantic schemas enforced via `llm.with_structured_output()`. This ensures:
- Type safety
- Consistent formatting
- Reliable parsing
- Validation of constraints

### 2. LangGraph State Management
- State flows through nodes sequentially
- Each node returns an updated state dictionary
- State persistence via checkpointer
- Reducers accumulate values (like actions_taken)

### 3. Tool Integration
- Tools are Python functions with `@tool` decorator
- Clear docstrings for LLM understanding
- Error handling for robustness
- Logging for debugging

### 4. Conversation Memory
The system maintains context through:
- Message history in state
- Conversation summaries
- Active document tracking
- Session persistence to disk

## Testing

The implementation can be tested with various inputs:

**Testing QA Intent**:
- "What is the revenue in doc1?"
- "Who attended the meeting in doc3?"
- "What are the work hours in doc5?"

**Testing Summarization Intent**:
- "Summarize doc1"
- "Give me an overview of doc2"
- "What are the key points in doc3?"

**Testing Calculation Intent**:
- "Calculate the profit from doc1"
- "What is the total Q1 sales from doc4?"
- "Add the January and February sales from doc4"

## Automatic Artifacts

When running the assistant, the following are automatically generated:

1. **logs/** directory: Contains tool usage logs in JSONL format
2. **sessions/** directory: Stores conversation history as JSON files

## Troubleshooting

**No API Key Error**:
- Ensure `.env` file exists with valid OPENAI_API_KEY

**Import Errors**:
- Run `pip install -r requirements.txt`
- Ensure Python 3.9+ is installed

**Tool Not Working**:
- Check logs/ directory for tool call details
- Verify document IDs are correct (doc1-doc5)

## Implementation Checklist

✅ Task 1.1: AnswerResponse Schema  
✅ Task 1.2: UserIntent Schema  
✅ Task 2.1: AgentState Properties  
✅ Task 2.2: Intent Classification Function  
✅ Task 2.3: Calculation & Summarization Agents  
✅ Task 2.4: Update Memory Function  
✅ Task 2.5: Workflow Creation  
✅ Task 2.6: State Persistence with InMemorySaver  
✅ Task 3.1: Chat Prompt Template  
✅ Task 3.2: Calculation System Prompt  
✅ Task 4.1: Calculator Tool  

## License

This project is for educational purposes as part of Udacity's LangChain course.

## Author

Udacity Student Project Submission
