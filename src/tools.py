"""
Tools for the document assistant agent.
"""
import re
import json
from typing import Any
from datetime import datetime
from langchain_core.tools import tool


class ToolLogger:
    """Logger for tracking tool usage."""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = log_dir
        import os
        os.makedirs(log_dir, exist_ok=True)
    
    def log_tool_call(self, tool_name: str, inputs: Any, output: Any, session_id: str = "default"):
        """Log a tool call with inputs and outputs."""
        import os
        log_file = os.path.join(self.log_dir, f"{session_id}_tool_log.jsonl")
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "tool": tool_name,
            "inputs": str(inputs),
            "output": str(output),
            "session_id": session_id
        }
        
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")


# Global tool logger instance
tool_logger = ToolLogger()


@tool
def document_reader(doc_id: str) -> str:
    """
    Read and retrieve the content of a document by its ID.
    
    Args:
        doc_id: The ID of the document to retrieve
        
    Returns:
        str: The content of the document
    """
    # Simulated document database
    documents = {
        "doc1": "Annual Report 2023\n\nRevenue: $1,250,000\nExpenses: $850,000\nNet Profit: $400,000\n\nThe company showed strong growth in Q4.",
        "doc2": "Product Specifications\n\nProduct: Widget Pro\nPrice: $299\nWeight: 2.5 kg\nDimensions: 30cm x 20cm x 10cm",
        "doc3": "Meeting Notes - Jan 2024\n\nAttendees: John, Sarah, Mike\nTopics: Q1 planning, budget allocation\nAction items: Review budget by end of month",
        "doc4": "Sales Data Q1 2024\n\nJanuary Sales: $125,000\nFebruary Sales: $145,000\nMarch Sales: $160,000\nTotal Q1: $430,000",
        "doc5": "Employee Handbook\n\nWork hours: 9 AM - 5 PM\nVacation days: 20 per year\nSick leave: 10 days per year\nRemote work: Allowed 2 days per week",
    }
    
    result = documents.get(doc_id, f"Document {doc_id} not found. Available documents: {', '.join(documents.keys())}")
    
    # Log the tool call
    tool_logger.log_tool_call("document_reader", {"doc_id": doc_id}, result)
    
    return result


def create_calculator_tool(session_id: str = "default"):
    """
    Factory function to create a calculator tool with session-specific logging.
    
    Args:
        session_id: Session ID for logging purposes
        
    Returns:
        A calculator tool function
    """
    
    @tool
    def calculator(expression: str) -> str:
        """
        Perform mathematical calculations on a given expression.
        
        Use this tool for ALL mathematical operations, no matter how simple.
        Supports basic arithmetic: +, -, *, /, **, (), and decimal numbers.
        
        Args:
            expression: A mathematical expression to evaluate (e.g., "2 + 2", "10 * 5 - 3")
            
        Returns:
            str: The result of the calculation as a string
            
        Examples:
            calculator("2 + 2") -> "4"
            calculator("125000 + 145000 + 160000") -> "430000"
            calculator("1250000 - 850000") -> "400000"
        """
        try:
            # Validate the expression for safety
            # Only allow numbers, basic operators, parentheses, decimal points, and spaces
            if not re.match(r'^[\d\s\+\-\*\/\(\)\.\*\*]+$', expression):
                error_msg = f"Invalid expression: {expression}. Only basic math operations are allowed."
                tool_logger.log_tool_call("calculator", {"expression": expression}, error_msg, session_id)
                return error_msg
            
            # Remove any potential dangerous patterns
            if '__' in expression or 'import' in expression or 'exec' in expression:
                error_msg = f"Potentially unsafe expression: {expression}"
                tool_logger.log_tool_call("calculator", {"expression": expression}, error_msg, session_id)
                return error_msg
            
            # Evaluate the expression
            result = eval(expression)
            
            # Convert result to string
            result_str = str(result)
            
            # Log the tool call
            tool_logger.log_tool_call("calculator", {"expression": expression}, result_str, session_id)
            
            return result_str
            
        except ZeroDivisionError:
            error_msg = "Error: Division by zero"
            tool_logger.log_tool_call("calculator", {"expression": expression}, error_msg, session_id)
            return error_msg
        except Exception as e:
            error_msg = f"Error evaluating expression: {str(e)}"
            tool_logger.log_tool_call("calculator", {"expression": expression}, error_msg, session_id)
            return error_msg
    
    return calculator


def get_available_tools(session_id: str = "default"):
    """
    Get all available tools for the agent.
    
    Args:
        session_id: Session ID for tool logging
        
    Returns:
        list: List of tool functions
    """
    return [
        document_reader,
        create_calculator_tool(session_id)
    ]
