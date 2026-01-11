"""
Pydantic schemas for structured outputs from the LangChain agent.
"""
from datetime import datetime
from typing import List, Literal
from pydantic import BaseModel, Field


class AnswerResponse(BaseModel):
    """
    Schema for structured Q&A responses.
    
    This schema ensures consistent formatting of answers and tracks 
    which documents were referenced.
    """
    question: str = Field(description="The original user question")
    answer: str = Field(description="The generated answer")
    sources: List[str] = Field(
        default_factory=list,
        description="List of source document IDs used"
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence score between 0 and 1"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="When the response was generated"
    )


class UserIntent(BaseModel):
    """
    Schema for intent classification.
    
    This schema helps the system understand what type of request 
    the user is making and route it to the appropriate agent.
    """
    intent_type: Literal["qa", "summarization", "calculation", "unknown"] = Field(
        description="The classified intent type"
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence in classification between 0 and 1"
    )
    reasoning: str = Field(
        description="Explanation for the classification"
    )


class SummarizationResponse(BaseModel):
    """Schema for summarization responses."""
    question: str = Field(description="The original user question")
    summary: str = Field(description="The generated summary")
    sources: List[str] = Field(
        default_factory=list,
        description="List of source document IDs used"
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence score"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="When the response was generated"
    )


class CalculationResponse(BaseModel):
    """Schema for calculation responses."""
    question: str = Field(description="The original user question")
    calculation: str = Field(description="The calculation performed")
    result: str = Field(description="The calculation result")
    sources: List[str] = Field(
        default_factory=list,
        description="List of source document IDs used"
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidence score"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="When the response was generated"
    )


class ConversationSummary(BaseModel):
    """Schema for conversation summaries."""
    summary: str = Field(description="Summary of the conversation")
    key_topics: List[str] = Field(
        default_factory=list,
        description="Key topics discussed"
    )
    document_references: List[str] = Field(
        default_factory=list,
        description="Documents referenced in conversation"
    )
