# agents/content_creation_agents.py
import asyncio
import random
from state_schema import GraphState
from student_twin import student_digital_twin_store # Using global for simplicity

# Mock LLM/Tool functions
async def mock_llm_for_content(prompt: str, modality: str) -> dict[str, any]:
    await asyncio.sleep(random.uniform(0.1, 0.5)) # Simulate API call
    return {
        "modality": modality,
        "data": f"Mock {modality} content for: {prompt[:100]}...",
        "difficulty_level": random.choice(["easy", "medium", "hard"]),
        "est_completion_time_m": random.randint(5, 20)
    }

async def _base_content_generator(state: GraphState, modality: str) -> dict[str, any]:
    student_id = state["student_id"]
    topic = state["current_topic"]
    profile = student_digital_twin_store.get_profile(student_id)
    preferences = profile.get("learning_preferences", {})
    
    prompt = f"Generate {modality} content for student {student_id} on topic '{topic}'. Preferences: {preferences}"
    print(f"[{modality.upper()}AGENT] Generating content for topic: {topic}")
    
    content_data = await mock_llm_for_content(prompt, modality)
    
    # Simulate student interaction immediately for this example
    simulated_interaction = {
        "quiz_score": random.uniform(0.5, 1.0) if modality != "image" else 1.0, # Images might not have quizzes
        "time_spent_seconds": content_data["est_completion_time_m"] * 60 * random.uniform(0.8, 1.2),
        "completed": True if random.random() > 0.1 else False, # Most students complete
        "content_id": f"{modality}_{topic}_{random.randint(1000,9999)}"
    }
    
    return {
        "generated_content": content_data,
        "student_interaction_data": simulated_interaction, # Pass along for evaluator
        "log": state.get("log", []) + [f"Generated {modality} for {topic}."]
    }

async def video_agent_node(state: GraphState) -> dict[str, any]:
    return await _base_content_generator(state, "video")

async def simulation_agent_node(state: GraphState) -> dict[str, any]:
    return await _base_content_generator(state, "simulation")

async def slide_deck_agent_node(state: GraphState) -> dict[str, any]:
    return await _base_content_generator(state, "slide_deck")

async def image_agent_node(state: GraphState) -> dict[str, any]:
    return await _base_content_generator(state, "image")

async def text_agent_node(state: GraphState) -> dict[str, any]:
    return await _base_content_generator(state, "text_reading")

CONTENT_AGENT_NODES = {
    "video": video_agent_node,
    "simulation": simulation_agent_node,
    "slide_deck": slide_deck_agent_node,
    "image": image_agent_node,
    "text": text_agent_node,
}