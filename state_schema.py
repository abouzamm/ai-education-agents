# state_schema.py
from typing import TypedDict, List, Optional, Dict, Any

class GraphState(TypedDict):
    student_id: str
    current_topic: str
    
    # Data from/for student twin (can be queried or is passed for convenience)
    student_profile_snapshot: Optional[Dict[str, Any]] # Snapshot at orchestration time

    # Content generation
    requested_content_type: Optional[str] # e.g., "video", "simulation"
    generated_content: Optional[Dict[str, Any]] # {"modality": "video", "data": "url/path", "difficulty": "medium"}
    
    # Evaluation
    student_interaction_data: Optional[Dict[str, Any]] # e.g., {"quiz_score": 0.75, "time_spent_seconds": 120}
    evaluation_feedback: Optional[Dict[str, Any]] # {"status": "reinforce/advance/reframe", "reason": "..."}
    
    # Orchestration
    next_node_decision: Optional[str] # Orchestrator's decision for conditional edge
    
    # General
    error: Optional[str]
    log: List[str] # For tracking the journey
    iteration_count: int # To prevent infinite loops in simulation