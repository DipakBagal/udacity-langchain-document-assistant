# Quick Start Guide

## Get Started in 3 Minutes! 🚀

### Step 1: Install Dependencies
```bash
cd doc_assistant_project
pip install -r requirements.txt
```

### Step 2: Configure API Key
```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# Replace "your_openai_api_key_here" with your actual key
```

### Step 3: Run the Assistant
```bash
python main.py
```

---

## Try These Example Queries

Once the assistant starts, try these:

### 1. Question Answering
```
You: What is the revenue in doc1?
You: What is the price of Widget Pro in doc2?
You: Who attended the meeting in doc3?
```

### 2. Summarization
```
You: Summarize doc1
You: Give me an overview of doc4
You: What are the key points in doc5?
```

### 3. Calculations
```
You: Calculate the profit from doc1
You: What is the total Q1 sales from doc4?
You: Add January and February sales from doc4
```

### 4. Multi-turn Conversations
```
You: What is the revenue in doc1?
Assistant: [responds]
You: What about the expenses?
Assistant: [responds with context]
You: Can you calculate the profit?
Assistant: [performs calculation]
```

---

## Available Documents

The system has these pre-loaded documents:

- **doc1**: Annual Report 2023 (revenue, expenses, profit)
- **doc2**: Product Specifications (Widget Pro details)
- **doc3**: Meeting Notes (January 2024)
- **doc4**: Sales Data Q1 2024 (monthly sales figures)
- **doc5**: Employee Handbook (work policies)

---

## Run Tests

To verify everything works:

```bash
python test_assistant.py
```

This will run comprehensive tests and show you:
- ✅ Intent classification working
- ✅ Document retrieval working
- ✅ Calculator tool working
- ✅ Memory persistence working
- ✅ Logging working

---

## Project Features

✨ **What This Assistant Can Do:**

1. **Understand Intent** - Automatically classifies your request
2. **Answer Questions** - Retrieves and analyzes documents
3. **Create Summaries** - Generates comprehensive overviews
4. **Perform Calculations** - Executes math on document data
5. **Remember Context** - Maintains conversation history
6. **Log Everything** - Tracks all tool usage

---

## File Structure After Running

```
doc_assistant_project/
├── sessions/              # Your conversation histories
│   └── session_20240112_143022.json
├── logs/                  # Tool usage logs
│   └── session_20240112_143022_tool_log.jsonl
└── ...                    # Other files
```

---

## Troubleshooting

**Problem: "OPENAI_API_KEY not found"**
- Solution: Make sure you created `.env` file with your API key

**Problem: "No module named 'langchain'"**
- Solution: Run `pip install -r requirements.txt`

**Problem: "Document not found"**
- Solution: Use doc1, doc2, doc3, doc4, or doc5 (these are pre-loaded)

---

## Next Steps

1. ✅ Try all three types of queries (Q&A, summarization, calculation)
2. ✅ Test multi-turn conversations
3. ✅ Check the generated `sessions/` and `logs/` directories
4. ✅ Read [README.md](README.md) for detailed documentation
5. ✅ Read [IMPLEMENTATION.md](IMPLEMENTATION.md) for technical details

---

## Need Help?

- 📖 See [README.md](README.md) for full documentation
- 🔧 See [IMPLEMENTATION.md](IMPLEMENTATION.md) for technical details
- ✅ See [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md) for rubric compliance

---

**Enjoy using your Document Assistant! 🎉**
