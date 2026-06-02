# agents/base_content_agent.py
from abc import ABC, abstractmethod
from typing import Dict, Any
from state_schema import GraphState # For type hinting if methods were part of classes
from student_twin import StudentDigitalTwin # For type hinting

class BaseContentAgent(ABC):
    def __init__(self, twin_store: StudentDigitalTwin):
        self.twin_store = twin_store

    @abstractmethod
    async def generate_content(self, state: GraphState) -> dict[str, any]:
        """
        Generates content based on student profile and current topic.
        Returns a dictionary representing the generated content and metadata.
        Example: {"modality": "video", "url": "...", "difficulty_level": "medium"}
        """
        pass

# This base class is more for conceptual grouping.
# In LangGraph, nodes are often functions, so we won't strictly inherit in the agent files.