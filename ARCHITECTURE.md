# Architecture Diagram

## Overall System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERACTION                         │
│                          (main.py)                              │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    DOCUMENT ASSISTANT                           │
│                     (assistant.py)                              │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  • Session Management                                     │  │
│  │  • Message Processing                                     │  │
│  │  • State Initialization                                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      LANGGRAPH WORKFLOW                         │
│                        (agent.py)                               │
│                                                                 │
│    START                                                        │
│      │                                                          │
│      ▼                                                          │
│  ┌──────────────────┐                                          │
│  │ classify_intent  │  ◄── Analyzes user input                 │
│  │                  │      Classifies into qa/summarization/   │
│  │                  │      calculation/unknown                 │
│  └────────┬─────────┘                                          │
│           │                                                     │
│           ▼                                                     │
│  ┌────────────────────────────────┐                            │
│  │   CONDITIONAL ROUTING          │                            │
│  │   Based on intent_type         │                            │
│  └─┬──────────┬──────────────┬───┘                            │
│    │          │              │                                 │
│    ▼          ▼              ▼                                 │
│  ┌────┐    ┌────┐         ┌────┐                              │
│  │ QA │    │SUM │         │CALC│                              │
│  └─┬──┘    └─┬──┘         └─┬──┘                              │
│    │          │              │                                 │
│    └──────────┴──────────────┘                                 │
│                │                                                │
│                ▼                                                │
│    ┌───────────────────┐                                       │
│    │  update_memory    │  ◄── Updates conversation context    │
│    │                   │      Tracks documents                 │
│    │                   │      Summarizes conversation          │
│    └─────────┬─────────┘                                       │
│              │                                                  │
│              ▼                                                  │
│            END                                                  │
└─────────────────────────────────────────────────────────────────┘


## State Flow

┌────────────────────────────────────────────────────────────────┐
│                        AGENT STATE                             │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │ user_input: str                                           │ │
│  │ messages: List[BaseMessage]                               │ │
│  │ intent: UserIntent                                        │ │
│  │ next_step: str                                            │ │
│  │ conversation_summary: str                                 │ │
│  │ active_documents: List[str]                               │ │
│  │ current_response: str                                     │ │
│  │ tools_used: List[str]                                     │ │
│  │ actions_taken: List[str]  ◄── Uses operator.add reducer  │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  Flows through:                                                │
│  classify_intent → agent → update_memory → END                │
└────────────────────────────────────────────────────────────────┘


## Memory Architecture

┌─────────────────────────────────────────────────────────────────┐
│                      MEMORY LAYERS                              │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  SHORT-TERM (In-State)                                  │   │
│  │  • Current messages                                     │   │
│  │  • Active documents                                     │   │
│  │  • Current response                                     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                           ▲                                     │
│                           │ flows to                            │
│                           ▼                                     │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  MEDIUM-TERM (Session)                                  │   │
│  │  • Conversation summaries                               │   │
│  │  • Document references                                  │   │
│  │  • Tool usage history                                   │   │
│  └─────────────────────────────────────────────────────────┘   │
│                           ▲                                     │
│                           │ persists to                         │
│                           ▼                                     │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  LONG-TERM (Disk)                                       │   │
│  │  • sessions/*.json (conversation history)               │   │
│  │  • logs/*.jsonl (tool call logs)                        │   │
│  │  • MemorySaver checkpointer (state snapshots)           │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘


## Tool Architecture

┌─────────────────────────────────────────────────────────────────┐
│                          TOOLS                                  │
│                                                                 │
│  ┌───────────────────────┐      ┌──────────────────────────┐   │
│  │  document_reader      │      │     calculator           │   │
│  │                       │      │                          │   │
│  │  • Retrieves docs     │      │  • Validates expression  │   │
│  │  • Returns content    │      │  • Evaluates safely      │   │
│  │  • Logs access        │      │  • Returns string        │   │
│  └──────────┬────────────┘      └──────────┬───────────────┘   │
│             │                               │                   │
│             └───────────┬───────────────────┘                   │
│                         │                                       │
│                         ▼                                       │
│              ┌──────────────────────┐                           │
│              │    ToolLogger        │                           │
│              │                      │                           │
│              │  • Creates logs dir  │                           │
│              │  • Writes JSONL      │                           │
│              │  • Per-session logs  │                           │
│              └──────────────────────┘                           │
└─────────────────────────────────────────────────────────────────┘


## Structured Output Flow

┌─────────────────────────────────────────────────────────────────┐
│                   STRUCTURED OUTPUTS                            │
│                                                                 │
│  User Input → LLM → Structured Output (Pydantic)               │
│                                                                 │
│  ┌─────────────────────┐                                        │
│  │   UserIntent        │  ◄── classify_intent                  │
│  │  • intent_type      │                                        │
│  │  • confidence       │                                        │
│  │  • reasoning        │                                        │
│  └─────────────────────┘                                        │
│                                                                 │
│  ┌─────────────────────┐                                        │
│  │  AnswerResponse     │  ◄── qa_agent                         │
│  │  • question         │                                        │
│  │  • answer           │                                        │
│  │  • sources          │                                        │
│  │  • confidence       │                                        │
│  │  • timestamp        │                                        │
│  └─────────────────────┘                                        │
│                                                                 │
│  ┌─────────────────────┐                                        │
│  │SummarizationResponse│  ◄── summarization_agent              │
│  │  • question         │                                        │
│  │  • summary          │                                        │
│  │  • sources          │                                        │
│  │  • confidence       │                                        │
│  │  • timestamp        │                                        │
│  └─────────────────────┘                                        │
│                                                                 │
│  ┌─────────────────────┐                                        │
│  │CalculationResponse  │  ◄── calculation_agent                │
│  │  • question         │                                        │
│  │  • calculation      │                                        │
│  │  • result           │                                        │
│  │  • sources          │                                        │
│  │  • confidence       │                                        │
│  │  • timestamp        │                                        │
│  └─────────────────────┘                                        │
│                                                                 │
│  ┌─────────────────────┐                                        │
│  │ConversationSummary  │  ◄── update_memory                    │
│  │  • summary          │                                        │
│  │  • key_topics       │                                        │
│  │  • document_refs    │                                        │
│  └─────────────────────┘                                        │
└─────────────────────────────────────────────────────────────────┘


## Example Flow: Calculation Request

┌─────────────────────────────────────────────────────────────────┐
│  USER: "Calculate the profit from doc1"                        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  classify_intent:                                               │
│  • Analyzes: "Calculate" → calculation intent                  │
│  • Sets: next_step = "calculation_agent"                       │
│  • Updates: actions_taken = ["classify_intent"]                │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  calculation_agent:                                             │
│  • Invokes: document_reader("doc1")                            │
│    → Returns: "Revenue: $1,250,000\nExpenses: $850,000..."    │
│  • Invokes: calculator("1250000 - 850000")                    │
│    → Returns: "400000"                                         │
│  • Generates: CalculationResponse                              │
│  • Updates: actions_taken += ["calculation_agent"]            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  update_memory:                                                 │
│  • Summarizes conversation                                      │
│  • Tracks active_documents = ["doc1"]                          │
│  • Updates: actions_taken += ["update_memory"]                │
│  • Sets: next_step = END                                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  RESPONSE:                                                      │
│  "Calculation: 1250000 - 850000                                │
│   Result: 400000                                               │
│                                                                │
│   The profit from doc1 is $400,000."                           │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  ARTIFACTS CREATED:                                             │
│  • logs/session_xyz_tool_log.jsonl (2 entries)                 │
│  • sessions/session_xyz.json (updated)                         │
│  • State in MemorySaver (thread_id = session_xyz)              │
└─────────────────────────────────────────────────────────────────┘


## Session Lifecycle

┌─────────────────────────────────────────────────────────────────┐
│                    SESSION LIFECYCLE                            │
│                                                                 │
│  1. START                                                       │
│     │                                                           │
│     ▼                                                           │
│  ┌────────────────────────────────────┐                        │
│  │ DocumentAssistant.__init__()       │                        │
│  │ • Initialize LLM                   │                        │
│  │ • Create workflow                  │                        │
│  └──────────────┬─────────────────────┘                        │
│                 │                                               │
│                 ▼                                               │
│  ┌────────────────────────────────────┐                        │
│  │ start_session()                    │                        │
│  │ • Generate session_id              │                        │
│  │ • Create Session object            │                        │
│  └──────────────┬─────────────────────┘                        │
│                 │                                               │
│                 ▼                                               │
│  ┌────────────────────────────────────┐                        │
│  │ process_message() [Loop]           │                        │
│  │ • Get tools for session            │                        │
│  │ • Create initial state             │                        │
│  │ • Set config (thread_id, llm)      │                        │
│  │ • Invoke workflow                  │                        │
│  │ • Save to session history          │                        │
│  │ • Save session to disk             │                        │
│  └──────────────┬─────────────────────┘                        │
│                 │                                               │
│                 ▼                                               │
│  ┌────────────────────────────────────┐                        │
│  │ END (user exits)                   │                        │
│  │ • Session saved to disk            │                        │
│  │ • Logs persisted                   │                        │
│  │ • Can be loaded later              │                        │
│  └────────────────────────────────────┘                        │
└─────────────────────────────────────────────────────────────────┘


## Config Dictionary Structure

┌─────────────────────────────────────────────────────────────────┐
│                      CONFIG DICTIONARY                          │
│                                                                 │
│  config = {                                                     │
│      "configurable": {                                          │
│          "thread_id": "session_20240112_143022",  ◄── For state│
│          "llm": ChatOpenAI(...),                  ◄── LLM inst │
│          "tools": [document_reader, calculator]   ◄── Available│
│      }                                                          │
│  }                                                              │
│                                                                 │
│  Accessed in nodes:                                             │
│  • llm = config["configurable"]["llm"]                          │
│  • tools = config["configurable"]["tools"]                      │
│  • thread_id used by MemorySaver for persistence               │
└─────────────────────────────────────────────────────────────────┘
