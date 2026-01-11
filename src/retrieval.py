"""
Simple document retrieval system.
"""
from typing import List, Dict


class DocumentRetriever:
    """Simple document retrieval system."""
    
    def __init__(self):
        """Initialize the document retriever."""
        self.documents = {
            "doc1": {
                "id": "doc1",
                "title": "Annual Report 2023",
                "content": "Revenue: $1,250,000\nExpenses: $850,000\nNet Profit: $400,000",
                "metadata": {"year": 2023, "type": "financial"}
            },
            "doc2": {
                "id": "doc2",
                "title": "Product Specifications",
                "content": "Product: Widget Pro\nPrice: $299\nWeight: 2.5 kg",
                "metadata": {"type": "product"}
            },
            "doc3": {
                "id": "doc3",
                "title": "Meeting Notes - Jan 2024",
                "content": "Attendees: John, Sarah, Mike\nTopics: Q1 planning",
                "metadata": {"date": "2024-01", "type": "meeting"}
            }
        }
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Retrieve relevant documents based on a query.
        
        Args:
            query: Search query
            top_k: Number of documents to return
            
        Returns:
            List of relevant documents
        """
        # Simple keyword-based retrieval
        results = []
        query_lower = query.lower()
        
        for doc_id, doc in self.documents.items():
            content_lower = doc["content"].lower()
            title_lower = doc["title"].lower()
            
            if any(word in content_lower or word in title_lower 
                   for word in query_lower.split()):
                results.append(doc)
        
        return results[:top_k]
    
    def get_document(self, doc_id: str) -> Dict:
        """Get a specific document by ID."""
        return self.documents.get(doc_id, {})
