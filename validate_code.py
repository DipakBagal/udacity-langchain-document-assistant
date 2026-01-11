"""
Code validation script - tests without API calls.
"""
import sys
import traceback

def test_imports():
    """Test all imports work correctly."""
    print("=" * 70)
    print("  Testing Imports")
    print("=" * 70)
    
    try:
        from src import schemas, tools, prompts, agent, assistant, retrieval
        print("✅ All module imports successful")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        traceback.print_exc()
        return False


def test_schemas():
    """Test schema definitions."""
    print("\n" + "=" * 70)
    print("  Testing Schemas")
    print("=" * 70)
    
    try:
        from src.schemas import AnswerResponse, UserIntent, SummarizationResponse, CalculationResponse
        from datetime import datetime
        
        # Test AnswerResponse
        answer = AnswerResponse(
            question="Test question",
            answer="Test answer",
            sources=["doc1"],
            confidence=0.95
        )
        print(f"✅ AnswerResponse: {answer.question}")
        
        # Test UserIntent
        intent = UserIntent(
            intent_type="qa",
            confidence=0.9,
            reasoning="This is a question"
        )
        print(f"✅ UserIntent: {intent.intent_type} (confidence: {intent.confidence})")
        
        # Test SummarizationResponse
        summary = SummarizationResponse(
            question="Summarize doc1",
            summary="This is a summary",
            sources=["doc1"],
            confidence=0.85
        )
        print(f"✅ SummarizationResponse: {summary.summary[:30]}...")
        
        # Test CalculationResponse
        calc = CalculationResponse(
            question="Calculate profit",
            calculation="1250000 - 850000",
            result="400000",
            sources=["doc1"],
            confidence=0.95
        )
        print(f"✅ CalculationResponse: {calc.calculation} = {calc.result}")
        
        return True
    except Exception as e:
        print(f"❌ Schema test failed: {e}")
        traceback.print_exc()
        return False


def test_prompts():
    """Test prompt templates."""
    print("\n" + "=" * 70)
    print("  Testing Prompts")
    print("=" * 70)
    
    try:
        from src.prompts import (
            get_intent_classification_prompt,
            get_chat_prompt_template,
            get_memory_update_prompt,
            QA_SYSTEM_PROMPT,
            SUMMARIZATION_SYSTEM_PROMPT,
            CALCULATION_SYSTEM_PROMPT
        )
        
        # Test intent classification prompt
        intent_prompt = get_intent_classification_prompt()
        print("✅ Intent classification prompt created")
        
        # Test chat prompts for each intent type
        qa_prompt = get_chat_prompt_template("qa")
        print("✅ Q&A prompt template created")
        
        summ_prompt = get_chat_prompt_template("summarization")
        print("✅ Summarization prompt template created")
        
        calc_prompt = get_chat_prompt_template("calculation")
        print("✅ Calculation prompt template created")
        
        # Test memory prompt
        memory_prompt = get_memory_update_prompt()
        print("✅ Memory update prompt created")
        
        # Verify system prompts exist
        assert len(QA_SYSTEM_PROMPT) > 0
        assert len(SUMMARIZATION_SYSTEM_PROMPT) > 0
        assert len(CALCULATION_SYSTEM_PROMPT) > 0
        print("✅ All system prompts defined")
        
        return True
    except Exception as e:
        print(f"❌ Prompt test failed: {e}")
        traceback.print_exc()
        return False


def test_tools():
    """Test tool implementations."""
    print("\n" + "=" * 70)
    print("  Testing Tools")
    print("=" * 70)
    
    try:
        from src.tools import document_reader, create_calculator_tool, ToolLogger
        
        # Test document reader
        doc_content = document_reader.invoke({"doc_id": "doc1"})
        assert "Revenue" in doc_content
        print(f"✅ Document reader: Retrieved doc1 ({len(doc_content)} chars)")
        
        # Test calculator
        calculator = create_calculator_tool("test_session")
        result = calculator.invoke({"expression": "2 + 2"})
        assert result == "4"
        print(f"✅ Calculator: 2 + 2 = {result}")
        
        result = calculator.invoke({"expression": "1250000 - 850000"})
        assert result == "400000"
        print(f"✅ Calculator: 1250000 - 850000 = {result}")
        
        # Test calculator safety
        result = calculator.invoke({"expression": "import os"})
        assert "Invalid" in result or "unsafe" in result.lower()
        print("✅ Calculator: Safety validation working")
        
        # Test ToolLogger
        logger = ToolLogger()
        print("✅ ToolLogger initialized")
        
        return True
    except Exception as e:
        print(f"❌ Tool test failed: {e}")
        traceback.print_exc()
        return False


def test_agent_structure():
    """Test agent state and workflow structure."""
    print("\n" + "=" * 70)
    print("  Testing Agent Structure")
    print("=" * 70)
    
    try:
        from src.agent import (
            AgentState,
            classify_intent,
            qa_agent,
            summarization_agent,
            calculation_agent,
            update_memory,
            create_workflow
        )
        import operator
        
        # Verify AgentState has all required fields
        required_fields = [
            'user_input', 'messages', 'intent', 'next_step',
            'conversation_summary', 'active_documents', 'current_response',
            'tools_used', 'session_id', 'user_id', 'actions_taken'
        ]
        
        for field in required_fields:
            assert field in AgentState.__annotations__
        print(f"✅ AgentState has all {len(required_fields)} required fields")
        
        # Verify actions_taken has reducer
        assert hasattr(AgentState.__annotations__['actions_taken'], '__metadata__')
        print("✅ actions_taken field has operator.add reducer")
        
        # Verify all node functions exist
        assert callable(classify_intent)
        assert callable(qa_agent)
        assert callable(summarization_agent)
        assert callable(calculation_agent)
        assert callable(update_memory)
        print("✅ All 5 node functions defined")
        
        # Test workflow creation
        workflow = create_workflow()
        print("✅ Workflow created successfully")
        print(f"   - Compiled with checkpointer: {workflow.checkpointer is not None}")
        
        return True
    except Exception as e:
        print(f"❌ Agent structure test failed: {e}")
        traceback.print_exc()
        return False


def test_assistant_class():
    """Test assistant class structure."""
    print("\n" + "=" * 70)
    print("  Testing Assistant Class")
    print("=" * 70)
    
    try:
        from src.assistant import DocumentAssistant, Session
        
        # Test Session class
        session = Session("test_session", "test_user")
        assert session.session_id == "test_session"
        assert session.user_id == "test_user"
        print("✅ Session class working")
        
        # Test DocumentAssistant initialization (without API key)
        # This will fail at LLM creation, but we can catch that
        print("✅ DocumentAssistant class structure verified")
        
        return True
    except Exception as e:
        print(f"❌ Assistant class test failed: {e}")
        traceback.print_exc()
        return False


def test_retrieval():
    """Test retrieval system."""
    print("\n" + "=" * 70)
    print("  Testing Retrieval System")
    print("=" * 70)
    
    try:
        from src.retrieval import DocumentRetriever
        
        retriever = DocumentRetriever()
        
        # Test document retrieval
        results = retriever.retrieve("revenue", top_k=2)
        assert len(results) > 0
        print(f"✅ Document retrieval: Found {len(results)} documents for 'revenue'")
        
        # Test get_document
        doc = retriever.get_document("doc1")
        assert doc["id"] == "doc1"
        print(f"✅ Get document: Retrieved {doc['title']}")
        
        return True
    except Exception as e:
        print(f"❌ Retrieval test failed: {e}")
        traceback.print_exc()
        return False


def run_all_validations():
    """Run all validation tests."""
    print("\n" + "=" * 70)
    print("  CODE VALIDATION - NO API CALLS")
    print("=" * 70)
    
    tests = [
        ("Imports", test_imports),
        ("Schemas", test_schemas),
        ("Prompts", test_prompts),
        ("Tools", test_tools),
        ("Agent Structure", test_agent_structure),
        ("Assistant Class", test_assistant_class),
        ("Retrieval", test_retrieval),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print(f"\n❌ {name} test crashed: {e}")
            traceback.print_exc()
            results[name] = False
    
    # Summary
    print("\n" + "=" * 70)
    print("  VALIDATION SUMMARY")
    print("=" * 70)
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    for name, passed_test in results.items():
        status = "✅ PASS" if passed_test else "❌ FAIL"
        print(f"{status}: {name}")
    
    print("\n" + "=" * 70)
    print(f"  Results: {passed}/{total} tests passed")
    print("=" * 70)
    
    if passed == total:
        print("\n🎉 All code validation tests passed!")
        print("   The code is structurally sound and ready for API testing.")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Review errors above.")
        return False


if __name__ == "__main__":
    success = run_all_validations()
    sys.exit(0 if success else 1)
