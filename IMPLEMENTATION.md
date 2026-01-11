# Implementation Documentation

## Overview

This document explains the implementation decisions, architecture, and key concepts for the Document Assistant project.

## Table of Contents

1. [State Management](#state-management)
2. [Memory System](#memory-system)
3. [Structured Outputs](#structured-outputs)
4. [Tool Implementation](#tool-implementation)
5. [Workflow Design](#workflow-design)
6. [Example Conversations](#example-conversations)

---

## State Management

### AgentState Structure

The `AgentState` TypedDict is the core data structure that flows through the entire workflow:

```python
class AgentState(TypedDict):
    user_input: str                           # Current user message
    messages: Annotated[List[BaseMessage], "The conversation messages"]
    intent: Optional[UserIntent]              # Classified intent
    next_step: Optional[str]                  # Next node to execute
    conversation_summary: Optional[str]       # Summary of conversation
    active_documents: List[str]               # Documents being discussed
    current_response: Optional[str]           # Current response being built
    tools_used: List[str]                     # Tools used in this turn
    session_id: str                           # Session identifier
    user_id: str                              # User identifier
    actions_taken: Annotated[List[str], operator.add]  # Accumulated actions
```

### State Reducers

The `actions_taken` field uses `operator.add` as a reducer, which means:

- Each node can append values to this list
- Values accumulate across the workflow
- Provides a complete audit trail of execution

**Example Flow:**
```
Initial: actions_taken = []
After classify_intent: actions_taken = ["classify_intent"]
After qa_agent: actions_taken = ["classify_intent", "qa_agent"]
After update_memory: actions_taken = ["classify_intent", "qa_agent", "update_memory"]
```

### State Updates

Each node function returns a dictionary that updates the state:

```python
def qa_agent(state: AgentState, config: dict) -> AgentState:
    # ... processing ...
    return {
        **state,  # Preserve existing state
        "current_response": response.answer,  # Update fields
        "active_documents": response.sources,
        "actions_taken": ["qa_agent"]  # Append to actions
    }
```

---

## Memory System

### Multi-Level Memory

The system maintains memory at three levels:

1. **Short-term (In-State)**
   - Current conversation messages
   - Active documents
   - Current response

2. **Medium-term (Session)**
   - Conversation summaries
   - Historical context
   - Document references

3. **Long-term (Disk)**
   - Session files in `sessions/`
   - Tool logs in `logs/`
   - Persistent across restarts

### MemorySaver Checkpointer

The workflow uses `MemorySaver` from LangGraph:

```python
from langgraph.checkpoint.memory import MemorySaver

checkpointer = MemorySaver()
workflow.compile(checkpointer=checkpointer)
```

**Benefits:**
- State persists across invocations
- Can resume conversations
- Enables conversation context
- Supports time-travel debugging

### Thread-based Persistence

Each session has a unique `thread_id`:

```python
config = {
    "configurable": {
        "thread_id": session_id,  # Links invocations together
        "llm": self.llm,
        "tools": tools
    }
}
```

Multiple invocations with the same `thread_id` share state.

---

## Structured Outputs

### Why Structured Outputs?

Instead of parsing LLM text responses, we use Pydantic schemas:

**Benefits:**
- ✅ Type safety
- ✅ Automatic validation
- ✅ Consistent formatting
- ✅ No parsing errors
- ✅ IDE support

### Implementation Pattern

```python
# 1. Define schema
class AnswerResponse(BaseModel):
    question: str
    answer: str
    sources: List[str]
    confidence: float = Field(ge=0.0, le=1.0)

# 2. Configure LLM
structured_llm = llm.with_structured_output(AnswerResponse)

# 3. Invoke
response = structured_llm.invoke(prompt)  # Returns AnswerResponse object
```

### Validation

Pydantic automatically validates:
- Field types (str, float, List, etc.)
- Constraints (ge=0, le=1)
- Required vs optional fields
- Literal values (intent_type must be "qa", "summarization", etc.)

---

## Tool Implementation

### Tool Decorator Pattern

LangChain tools use the `@tool` decorator:

```python
@tool
def calculator(expression: str) -> str:
    """
    Perform mathematical calculations.
    
    The docstring is used by the LLM to understand the tool.
    """
    # Implementation
    return result
```

### Calculator Tool Design

**Safety Features:**
1. **Regex Validation**: Only allows safe characters
   ```python
   if not re.match(r'^[\d\s\+\-\*\/\(\)\.\*\*]+$', expression):
       return error
   ```

2. **Dangerous Pattern Detection**:
   ```python
   if '__' in expression or 'import' in expression:
       return error
   ```

3. **Error Handling**:
   ```python
   try:
       result = eval(expression)
   except ZeroDivisionError:
       return "Error: Division by zero"
   ```

### Tool Logging

Every tool call is logged:

```python
tool_logger.log_tool_call(
    tool_name="calculator",
    inputs={"expression": "2 + 2"},
    output="4",
    session_id="session_123"
)
```

**Log Format (JSONL):**
```json
{"timestamp": "2024-01-01T10:00:00", "tool": "calculator", "inputs": "2+2", "output": "4", "session_id": "session_123"}
```

---

## Workflow Design

### Node Structure

```
START
  ↓
classify_intent ──────────┐
  ↓                       │
[Conditional Routing]     │
  ↓                       │
├─→ qa_agent ─────────────┤
├─→ summarization_agent ──┤
└─→ calculation_agent ────┤
  ↓                       │
update_memory ←───────────┘
  ↓
END
```

### Routing Logic

The `route_intent` function determines the next node:

```python
def route_intent(state: AgentState) -> str:
    return state.get("next_step", "qa_agent")
```

The `classify_intent` node sets `next_step` based on intent:

```python
if intent.intent_type == "qa":
    next_step = "qa_agent"
elif intent.intent_type == "summarization":
    next_step = "summarization_agent"
elif intent.intent_type == "calculation":
    next_step = "calculation_agent"
else:
    next_step = "qa_agent"  # Default
```

### Edge Types

1. **Conditional Edges**: Branch based on state
   ```python
   workflow.add_conditional_edges(
       "classify_intent",
       route_intent,
       {"qa_agent": "qa_agent", ...}
   )
   ```

2. **Direct Edges**: Always follow
   ```python
   workflow.add_edge("qa_agent", "update_memory")
   ```

### Config Passing

The `config` dictionary carries context through nodes:

```python
config = {
    "configurable": {
        "thread_id": session_id,
        "llm": llm_instance,
        "tools": tool_list
    }
}
```

Each node accesses config:
```python
def qa_agent(state: AgentState, config: dict) -> AgentState:
    llm = config["configurable"]["llm"]
    tools = config["configurable"]["tools"]
    # ... use llm and tools
```

---

## Example Conversations

### Example 1: Question Answering

**User**: "What is the revenue in doc1?"

**Flow:**
1. `classify_intent` → intent_type="qa", next_step="qa_agent"
2. `qa_agent` → Uses document_reader tool, generates answer
3. `update_memory` → Stores context

**Response**: "Based on doc1 (Annual Report 2023), the revenue is $1,250,000."

**State Changes:**
```python
actions_taken: ["classify_intent", "qa_agent", "update_memory"]
tools_used: ["document_reader"]
active_documents: ["doc1"]
```

---

### Example 2: Calculation

**User**: "Calculate the profit from doc1"

**Flow:**
1. `classify_intent` → intent_type="calculation"
2. `calculation_agent` → Uses document_reader + calculator
3. `update_memory` → Updates context

**Tool Calls:**
```
1. document_reader(doc_id="doc1")
   → "Revenue: $1,250,000\nExpenses: $850,000..."

2. calculator(expression="1250000 - 850000")
   → "400000"
```

**Response**: 
```
Calculation: 1250000 - 850000
Result: 400000

The profit from doc1 is $400,000.
```

---

### Example 3: Multi-turn Conversation

**Turn 1:**
- User: "What is the revenue in doc1?"
- Assistant: "The revenue is $1,250,000"

**State after turn 1:**
```python
active_documents: ["doc1"]
conversation_summary: "Discussed revenue from doc1"
```

**Turn 2:**
- User: "What about expenses?" (no document mentioned!)
- Assistant: "The expenses are $850,000" (remembers doc1 from context)

**How it works:**
- `update_memory` tracked doc1 in `active_documents`
- `classify_intent` sees conversation history
- LLM understands "expenses" refers to same document

---

## Key Implementation Decisions

### 1. Separate Agents vs Single Agent

**Decision**: Separate specialized agents

**Reasoning:**
- Clear separation of concerns
- Specialized prompts for each task
- Easier to test and debug
- Better structured outputs

### 2. Tool-based Document Access

**Decision**: Tools instead of retrieval chain

**Reasoning:**
- LLM controls document selection
- Explicit tool usage logging
- Flexible querying
- Easier to extend

### 3. Structured Output Everywhere

**Decision**: Pydantic schemas for all outputs

**Reasoning:**
- Type safety
- Validation
- Consistent interfaces
- Better error handling

### 4. Session-based Logging

**Decision**: Separate log files per session

**Reasoning:**
- Easy to debug specific sessions
- No log file conflicts
- Clear audit trail
- JSONL format for streaming

---

## Testing Strategy

### Unit Tests (Not Included)

Could test individual components:
- Schema validation
- Tool functions
- Prompt formatting

### Integration Tests (test_assistant.py)

Tests full workflow:
- Intent classification accuracy
- Tool usage
- State persistence
- Memory retention

### Manual Testing (main.py)

Interactive testing:
- Natural conversation
- Edge cases
- Error handling

---

## Deployment Considerations

### Production Improvements

1. **Better Document Store**
   - Replace mock documents with real database
   - Add vector search for retrieval
   - Implement document ingestion

2. **Error Recovery**
   - Retry logic for API failures
   - Fallback strategies
   - User-friendly error messages

3. **Monitoring**
   - Structured logging (e.g., JSON logs)
   - Performance metrics
   - Usage analytics

4. **Security**
   - Input sanitization
   - Rate limiting
   - API key rotation

---

## Conclusion

This implementation demonstrates:
- ✅ Proper LangGraph state management
- ✅ Persistent memory with checkpointers
- ✅ Structured outputs with Pydantic
- ✅ Safe tool implementation
- ✅ Modular, testable architecture
- ✅ Comprehensive logging
- ✅ Session management

The system successfully routes requests, maintains context, and provides accurate responses across multiple interaction types.
