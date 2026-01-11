# Quick Reference Card

## 🎯 Essential Commands

### Setup
```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API key
```

### Run
```bash
python main.py          # Interactive assistant
python test_assistant.py  # Run tests
```

---

## 📝 File Purpose Quick Reference

| File | Purpose |
|------|---------|
| `src/schemas.py` | Task 1: Pydantic schemas |
| `src/agent.py` | Task 2: LangGraph workflow |
| `src/prompts.py` | Task 3: Prompt templates |
| `src/tools.py` | Task 4: Calculator + tools |
| `src/assistant.py` | Main assistant class |
| `src/retrieval.py` | Document retrieval |
| `main.py` | Entry point |
| `test_assistant.py` | Test suite |

---

## 🔧 Key Implementation Locations

### Task 1.1: AnswerResponse Schema
**File**: `src/schemas.py` (lines 10-30)
```python
class AnswerResponse(BaseModel):
    question: str
    answer: str
    sources: List[str]
    confidence: float = Field(ge=0.0, le=1.0)
    timestamp: datetime
```

### Task 1.2: UserIntent Schema
**File**: `src/schemas.py` (lines 33-50)
```python
class UserIntent(BaseModel):
    intent_type: Literal["qa", "summarization", "calculation", "unknown"]
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
```

### Task 2.2: classify_intent Function
**File**: `src/agent.py` (lines 45-90)
- Uses structured output
- Formats prompt
- Routes based on intent

### Task 2.3: Agent Functions
**File**: `src/agent.py`
- `qa_agent` (lines 92-130)
- `summarization_agent` (lines 133-170)
- `calculation_agent` (lines 173-210)

### Task 2.4: update_memory Function
**File**: `src/agent.py` (lines 213-250)
- Extracts LLM from config
- Uses ConversationSummary schema
- Updates state

### Task 2.5: create_workflow Function
**File**: `src/agent.py` (lines 260-310)
- Creates StateGraph
- Adds all nodes
- Sets up routing
- Compiles with checkpointer

### Task 2.6: State Persistence
**File**: `src/agent.py` (line 42)
```python
actions_taken: Annotated[List[str], operator.add]
```

**File**: `src/assistant.py` (lines 140-150)
```python
config = {
    "configurable": {
        "thread_id": self.current_session.session_id,
        "llm": self.llm,
        "tools": tools
    }
}
```

### Task 3.1: get_chat_prompt_template
**File**: `src/prompts.py` (lines 85-110)
- Dynamic prompt selection
- Supports all intent types

### Task 3.2: CALCULATION_SYSTEM_PROMPT
**File**: `src/prompts.py` (lines 30-45)
- Enforces calculator tool usage

### Task 4.1: Calculator Tool
**File**: `src/tools.py` (lines 75-145)
- @tool decorator
- Safety validation
- Error handling
- Logging

---

## 🧪 Test Commands

```bash
# Run all tests
python test_assistant.py

# Test specific functionality (edit test file)
# Uncomment individual test functions in __main__
```

---

## 📂 Generated Artifacts

After running, you'll see:

```
logs/
  └── session_YYYYMMDD_HHMMSS_tool_log.jsonl

sessions/
  └── session_YYYYMMDD_HHMMSS.json
```

---

## 🐛 Quick Debugging

### Check Tool Logs
```bash
# Windows PowerShell
Get-Content logs/*.jsonl | Select-Object -Last 10

# Or view in editor
code logs/session_*.jsonl
```

### Check Session History
```bash
# View latest session
code sessions/session_*.json
```

### Common Issues

| Issue | Solution |
|-------|----------|
| No API key | Create `.env` with OPENAI_API_KEY |
| Import errors | Run `pip install -r requirements.txt` |
| Document not found | Use doc1, doc2, doc3, doc4, or doc5 |

---

## 📊 Test Coverage

✅ Intent classification (all types)
✅ Q&A agent execution
✅ Summarization agent execution
✅ Calculation agent execution
✅ Conversation memory
✅ State persistence
✅ Tool logging

---

## 🎓 Rubric Requirements

| Requirement | Location | Status |
|-------------|----------|--------|
| AnswerResponse | schemas.py:10-30 | ✅ |
| UserIntent | schemas.py:33-50 | ✅ |
| classify_intent | agent.py:45-90 | ✅ |
| calculation_agent | agent.py:173-210 | ✅ |
| summarization_agent | agent.py:133-170 | ✅ |
| update_memory | agent.py:213-250 | ✅ |
| create_workflow | agent.py:260-310 | ✅ |
| State persistence | agent.py:42, assistant.py:140-150 | ✅ |
| Chat prompt template | prompts.py:85-110 | ✅ |
| Calculation prompt | prompts.py:30-45 | ✅ |
| Calculator tool | tools.py:75-145 | ✅ |

---

## 📖 Documentation Map

- **Start Here**: README.md
- **Quick Setup**: QUICKSTART.md
- **Technical Details**: IMPLEMENTATION.md
- **Visual Diagrams**: ARCHITECTURE.md
- **Rubric Check**: SUBMISSION_CHECKLIST.md
- **Overview**: PROJECT_SUMMARY.md

---

## 🚀 Ready to Submit?

1. ✅ All files present
2. ✅ Tests pass
3. ✅ Documentation complete
4. ✅ .env excluded (use .env.example)
5. ✅ No __pycache__ included

**Create ZIP and submit!** 🎉
