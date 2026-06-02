# agents/orchestrator_agent.py
import asyncio
import random
from state_schema import GraphState
from student_twin import student_digital_twin_store # Using global for simplicity
from .content_creation_agents import CONTENT_AGENT_NODES

# Mock curriculum
CURRICULUM = [
    "Introduction to Algebra",
    "Linear Equations",
    "Quadratic Equations",
    "Polynomials",
    "Functions and Graphs"
]

MAX_ITERATIONS_PER_TOPIC = 3 # To prevent getting stuck on one topic with one modality

async def orchestrator_agent_node(state: GraphState) -> dict[str, any]:
    student_id = state["student_id"]
    evaluation_feedback = state.get("evaluation_feedback")
    current_topic = state.get("current_topic", CURRICULUM[0]) # Start with first topic if none
    
    profile = student_digital_twin_store.get_profile(student_id)
    student_profile_snapshot = profile.copy() # Pass a snapshot

    # Iteration count for topic to switch modality if stuck
    topic_iteration_count = state.get("topic_specific_iteration", 0)

    print(f"\n[ORCHESTRATOR] Student: {student_id}, Current Topic: {current_topic}, Iteration: {state['iteration_count']}")
    if evaluation_feedback:
        print(f"[ORCHESTRATOR] Received evaluation: {evaluation_feedback.get('status')}")

    next_topic = current_topic
    action = "initial" # Default action

    if evaluation_feedback:
        action = evaluation_feedback.get("status", "reinforce")
        if action == "advance":
            # Move to next topic
            try:
                current_topic_idx = CURRICULUM.index(current_topic)
                if current_topic_idx + 1 < len(CURRICULUM):
                    next_topic = CURRICULUM[current_topic_idx + 1]
                    student_digital_twin_store.update_profile(student_id, {"current_topic_index": current_topic_idx + 1})
                    print(f"[ORCHESTRATOR] Advancing to topic: {next_topic}")
                    topic_iteration_count = 0 # Reset for new topic
                else:
                    print("[ORCHESTRATOR] Curriculum completed!")
                    return {
                        "student_id": student_id, # Keep student_id for final state
                        "current_topic": current_topic, # Keep current_topic
                        "next_node_decision": "__FINISH__", 
                        "log": state.get("log", []) + ["Curriculum completed."]
                    }
            except ValueError: 
                print(f"[ORCHESTRATOR] Error: Current topic {current_topic} not in curriculum.")
                return {
                    "student_id": student_id,
                    "current_topic": current_topic,
                    "error": "Topic not in curriculum", 
                    "next_node_decision": "__FINISH__"
                }
        elif action in ["reinforce", "reframe"]:
            topic_iteration_count += 1
            print(f"[ORCHESTRATOR] Reinforcing/Reframing topic: {current_topic}. Attempt {topic_iteration_count} for this topic.")


    # Select content agent
    available_modalities = list(CONTENT_AGENT_NODES.keys())
    preferred_modality = profile.get("learning_preferences", {}).get("preferred_modality", "video")
    
    # Avoid immediate repetition of the same modality for the same topic if reinforcing
    # --- MODIFIED SECTION START ---
    generated_content_data = state.get("generated_content") # This will be None or a dict
    last_modality = generated_content_data.get("modality") if generated_content_data else None
    # --- MODIFIED SECTION END ---
    
    selected_modality = None
    if action == "initial" or action == "advance": # Starting fresh on a topic
        if preferred_modality in available_modalities:
            selected_modality = preferred_modality
        else:
            selected_modality = random.choice(available_modalities)
    elif topic_iteration_count >= MAX_ITERATIONS_PER_TOPIC:
        print(f"[ORCHESTRATOR] Max iterations for {current_topic} reached. Forcing different modality or advance.")
        if last_modality and len(available_modalities) > 1:
            possible_modalities = [m for m in available_modalities if m != last_modality]
            selected_modality = random.choice(possible_modalities) if possible_modalities else random.choice(available_modalities)
        else:
            selected_modality = random.choice(available_modalities)
        # Optional: Force advance after max retries if desired (uncomment and adapt)
        # current_topic_idx = CURRICULUM.index(current_topic)
        # if current_topic_idx + 1 < len(CURRICULUM):
        #     next_topic = CURRICULUM[current_topic_idx + 1]
        #     student_digital_twin_store.update_profile(student_id, {"current_topic_index": current_topic_idx + 1})
        #     action = "advance" # To reset modality selection for new topic
        #     selected_modality = profile.get("learning_preferences", {}).get("preferred_modality", "video") # Start fresh on new topic
        #     print(f"[ORCHESTRATOR] Max retries for {current_topic}. Forcing advance to {next_topic}.")
        # else: # Reached end of curriculum
        #     print("[ORCHESTRATOR] Max retries and curriculum completed!")
        #     return {"student_id": student_id, "current_topic": current_topic, "next_node_decision": "__FINISH__", "log": state.get("log", []) + ["Max retries for last topic. Curriculum completed."]}
        topic_iteration_count = 0 # Reset for new topic or if we switch strategy
    else: # Reinforce or Reframe
        if last_modality and len(available_modalities) > 1:
            possible_modalities = [m for m in available_modalities if m != last_modality]
            selected_modality = random.choice(possible_modalities) if possible_modalities else random.choice(available_modalities)
        else:
            selected_modality = random.choice(available_modalities)

    if not selected_modality: # Fallback if somehow not set (e.g. if action=advance logic was changed)
        selected_modality = random.choice(available_modalities)

    print(f"[ORCHESTRATOR] Selected modality: {selected_modality} for topic: {next_topic}")

    return {
        "student_id": student_id, # Ensure student_id is always passed
        "student_profile_snapshot": student_profile_snapshot,
        "current_topic": next_topic,
        "requested_content_type": selected_modality,
        "next_node_decision": selected_modality, 
        "log": state.get("log", []) + [f"Orchestrator chose {selected_modality} for '{next_topic}'."],
        "topic_specific_iteration": topic_iteration_count,
        "evaluation_feedback": None, 
        "generated_content": None, 
        "student_interaction_data": None,
        "iteration_count": state.get("iteration_count", 0) # Preserve or increment iteration_count
    }

# This function will be used by add_conditional_edges
# It inspects the state and returns the name of the next node
def route_to_content_agent_or_finish(state: GraphState) -> str:
    decision = state.get("next_node_decision")
    if decision == "__FINISH__":
        return "__FINISH__"
    if decision and decision in CONTENT_AGENT_NODES:
        return decision 
    
    print(f"[ROUTER] Warning: Unknown decision '{decision}' or no decision. Defaulting to FINISH.")
    return "__FINISH__"