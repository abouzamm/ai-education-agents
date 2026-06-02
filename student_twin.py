# student_twin.py
import json
from typing import Dict, Any, List

class StudentDigitalTwin:
    """
    A stateful data store for student profiles.
    In a real system, this would connect to a database.
    """
    def __init__(self):
        self.profiles: Dict[str, Dict[str, Any]] = {}

    def _ensure_profile_exists(self, student_id: str):
        if student_id not in self.profiles:
            self.profiles[student_id] = {
                "learning_preferences": {"preferred_modality": "video", "difficulty_level": "medium"},
                "prior_performance_metrics": [], # List of {"topic": str, "score": float, "attempts": int}
                "academic_goals": ["master_calculus_101"],
                "engagement_history": [], # List of {"content_id": str, "time_spent_s": int, "completed": bool}
                "current_topic_index": 0, # To track progress through a curriculum
                "topics_completed": set()
            }

    def get_profile(self, student_id: str) -> Dict[str, Any]:
        self._ensure_profile_exists(student_id)
        return self.profiles[student_id]

    def update_profile(self, student_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        self._ensure_profile_exists(student_id)
        # Deep update for nested dicts like learning_preferences if needed,
        # but for this example, direct assignment for top-level keys is fine.
        for key, value in updates.items():
            if key in ["prior_performance_metrics", "engagement_history"] and isinstance(value, list):
                self.profiles[student_id][key].extend(value)
            elif key == "topics_completed" and isinstance(value, str): # Add one topic to set
                self.profiles[student_id].setdefault("topics_completed", set()).add(value)
            else:
                self.profiles[student_id][key] = value
        return self.profiles[student_id]

    def record_performance(self, student_id: str, topic: str, score: float, attempts_increment: int = 1):
        self._ensure_profile_exists(student_id)
        metrics = self.profiles[student_id]["prior_performance_metrics"]
        for metric in metrics:
            if metric["topic"] == topic:
                metric["score"] = score # Could average or take latest
                metric["attempts"] += attempts_increment
                return
        metrics.append({"topic": topic, "score": score, "attempts": attempts_increment})

    def record_engagement(self, student_id: str, content_id: str, time_spent_s: int, completed: bool):
        self._ensure_profile_exists(student_id)
        self.profiles[student_id]["engagement_history"].append({
            "content_id": content_id,
            "time_spent_s": time_spent_s,
            "completed": completed
        })

# Global instance (for simplicity in this example)
# In a real app, this might be a service or managed by a DI framework.
student_digital_twin_store = StudentDigitalTwin()

# Example usage:
student_digital_twin_store.update_profile("student_001", {
    "learning_preferences": {"preferred_modality": "simulation", "pace": "fast"},
    "academic_goals": ["Understand Quantum Physics Basics"]
})
student_digital_twin_store.record_performance("student_001", "Classical Mechanics", 0.85)
# print(student_digital_twin_store.get_profile("student_001"))