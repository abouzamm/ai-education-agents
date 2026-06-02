# agents/evaluator_agent.py
import asyncio
import random
from state_schema import GraphState
from student_twin import student_digital_twin_store # Using global for simplicity

async def evaluator_agent_node(state: GraphState) -> dict[str, any]:
    student_id = state["student_id"]
    topic = state["current_topic"]
    interaction_data = state.get("student_interaction_data")
    generated_content = state.get("generated_content")

    if not interaction_data or not generated_content:
        return {
            "error": "Evaluator: Missing interaction data or generated content.",
            "log": state.get("log", []) + ["Evaluator error: Missing data."]
        }

    print(f"[EVALUATOR] Evaluating interaction for topic: {topic}, student: {student_id}")
    await asyncio.sleep(random.uniform(0.1, 0.3)) # Simulate evaluation processing

    quiz_score = interaction_data.get("quiz_score", 0.7) # Default if no score
    
    # Update student twin
    student_digital_twin_store.record_performance(student_id, topic, quiz_score)
    student_digital_twin_store.record_engagement(
        student_id,
        interaction_data.get("content_id", "unknown_content"),
        interaction_data.get("time_spent_seconds", 0),
        interaction_data.get("completed", False)
    )

    feedback: Dict[str, Any] = {}
    if quiz_score >= 0.8 and interaction_data.get("completed", False):
        feedback["status"] = "advance"
        feedback["reason"] = f"Excellent performance (score: {quiz_score:.2f}). Ready for next topic."
        student_digital_twin_store.update_profile(student_id, {"topics_completed": topic})
    elif quiz_score >= 0.6:
        feedback["status"] = "reinforce"
        feedback["reason"] = f"Good effort (score: {quiz_score:.2f}), but some areas need reinforcement. Try a different modality."
    else:
        feedback["status"] = "reframe"
        feedback["reason"] = f"Significant challenges (score: {quiz_score:.2f}). Let's reframe this topic with a foundational approach."

    print(f"[EVALUATOR] Feedback: {feedback['status']} - {feedback['reason']}")
    return {
        "evaluation_feedback": feedback,
        "log": state.get("log", []) + [f"Evaluated '{topic}': {feedback['status']}."]
    }