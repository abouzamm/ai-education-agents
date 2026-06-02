# main.py
import asyncio
from langgraph.graph import StateGraph, END
from state_schema import GraphState
from student_twin import student_digital_twin_store # So it's initialized
from agents.orchestrator_agent import orchestrator_agent_node, route_to_content_agent_or_finish
from agents.evaluator_agent import evaluator_agent_node
from agents.content_creation_agents import (
    video_agent_node,
    simulation_agent_node,
    slide_deck_agent_node,
    image_agent_node,
    text_agent_node,
    CONTENT_AGENT_NODES # Used for mapping in conditional edges
)

# Define node names for clarity
ORCHESTRATOR_NODE = "orchestrator"
EVALUATOR_NODE = "evaluator"
VIDEO_AGENT_NODE = "video_content_agent"
SIMULATION_AGENT_NODE = "simulation_content_agent"
SLIDEDECK_AGENT_NODE = "slidedeck_content_agent"
IMAGE_AGENT_NODE = "image_content_agent"
TEXT_AGENT_NODE = "text_content_agent"

async def run_learning_journey(student_id: str, initial_topic: str, max_iterations: int = 10):
    # Initialize workflow
    workflow = StateGraph(GraphState)

    # Add nodes
    workflow.add_node(ORCHESTRATOR_NODE, orchestrator_agent_node)
    workflow.add_node(EVALUATOR_NODE, evaluator_agent_node)
    
    # Add content creation agent nodes
    # The keys here ("video", "simulation", etc.) must match what orchestrator_agent_node
    # puts into state["next_node_decision"] and what route_to_content_agent expects.
    # The node names (VIDEO_AGENT_NODE, etc.) are the actual graph node names.
    content_node_map = {
        "video": VIDEO_AGENT_NODE,
        "simulation": SIMULATION_AGENT_NODE,
        "slide_deck": SLIDEDECK_AGENT_NODE,
        "image": IMAGE_AGENT_NODE,
        "text": TEXT_AGENT_NODE,
    }
    workflow.add_node(VIDEO_AGENT_NODE, video_agent_node)
    workflow.add_node(SIMULATION_AGENT_NODE, simulation_agent_node)
    workflow.add_node(SLIDEDECK_AGENT_NODE, slide_deck_agent_node)
    workflow.add_node(IMAGE_AGENT_NODE, image_agent_node)
    workflow.add_node(TEXT_AGENT_NODE, text_agent_node)

    # Set entry point
    workflow.set_entry_point(ORCHESTRATOR_NODE)

    # Define edges
    # Orchestrator conditionally routes to a content agent OR finishes
    workflow.add_conditional_edges(
        ORCHESTRATOR_NODE,
        route_to_content_agent_or_finish, # Function that inspects state and returns next node's name
        {
            "video": VIDEO_AGENT_NODE, # if route_to_content_agent returns "video"
            "simulation": SIMULATION_AGENT_NODE,
            "slide_deck": SLIDEDECK_AGENT_NODE,
            "image": IMAGE_AGENT_NODE,
            "text": TEXT_AGENT_NODE,
            "__FINISH__": END # If route_to_content_agent returns "__FINISH__"
        }
    )

    # Content agents all route to the Evaluator
    workflow.add_edge(VIDEO_AGENT_NODE, EVALUATOR_NODE)
    workflow.add_edge(SIMULATION_AGENT_NODE, EVALUATOR_NODE)
    workflow.add_edge(SLIDEDECK_AGENT_NODE, EVALUATOR_NODE)
    workflow.add_edge(IMAGE_AGENT_NODE, EVALUATOR_NODE)
    workflow.add_edge(TEXT_AGENT_NODE, EVALUATOR_NODE)

    # Evaluator routes back to Orchestrator for the next cycle
    workflow.add_edge(EVALUATOR_NODE, ORCHESTRATOR_NODE)

    # Compile the graph
    app = workflow.compile()
    
    

    # Initial state for the student
    initial_state: GraphState = {
        "student_id": student_id,
        "current_topic": initial_topic,
        "student_profile_snapshot": None,
        "requested_content_type": None,
        "generated_content": None,
        "student_interaction_data": None,
        "evaluation_feedback": None,
        "next_node_decision": None,
        "error": None,
        "log": [f"Starting learning journey for {student_id} on topic '{initial_topic}'."],
        "iteration_count": 0,
        "topic_specific_iteration": 0 # Initialize for orchestrator logic
    }
    app = workflow.compile()

    from IPython.display import Image, display
    from langchain_core.runnables.graph import CurveStyle, MermaidDrawMethod, NodeStyles

    display(
        Image(
            app.get_graph().draw_mermaid_png(
                draw_method=MermaidDrawMethod.API,
            )
        )
    )
    # Run the graph
    print(f"\n--- Simulating Learning Journey for {student_id} ---")
    async for event in app.astream(initial_state, {"recursion_limit": max_iterations * 3}): # recursion_limit needs to be high enough for cycles
        for node_name, output_state in event.items():
            print(f"\n--- Executed Node: {node_name} ---")
            # print("Full State After Node:")
            # for key, value in output_state.items():
            #     print(f"  {key}: {value}")
            
            # More concise output:
            if "log" in output_state and output_state["log"]:
                print(f"  Log: {output_state['log'][-1]}") # Print last log message
            if "error" in output_state and output_state["error"]:
                print(f"  ERROR: {output_state['error']}")
                return # Stop on error
            
            # Update iteration count for the main loop control
            # This needs to be done carefully. The state passed to astream is the input.
            # The output_state is what's passed to the *next* node.
            # We need a way to increment a global counter or pass it through state.
            # Let's use the state's iteration_count.
            if node_name == ORCHESTRATOR_NODE: # A full cycle roughly ends after orchestrator runs again
                current_iter = output_state.get("iteration_count", 0)
                output_state["iteration_count"] = current_iter + 1 # This will be input to the next node
                if output_state["iteration_count"] >= max_iterations:
                    print(f"\n--- Max iterations ({max_iterations}) reached. Ending simulation. ---")
                    return # Exit the async for loop

    final_profile = student_digital_twin_store.get_profile(student_id)
    print(f"\n--- Learning Journey Ended for {student_id} ---")
    print("Final Student Profile:")
    import json
    print(json.dumps(final_profile, indent=2, default=str)) # default=str for sets

if __name__ == "__main__":
    student_id_to_simulate = "student_007"
    # Ensure student exists with some initial preferences if desired
    student_digital_twin_store.update_profile(student_id_to_simulate, {
        "learning_preferences": {"preferred_modality": "simulation", "difficulty_level": "medium"},
        "academic_goals": ["Master LangGraph Educational System"],
        "topics_completed": set() # Ensure it's a set
    })
    
    # Run the simulation
    # Make sure an event loop is running if not in Jupyter/IPython
    try:
        asyncio.run(run_learning_journey(
            student_id=student_id_to_simulate, 
            initial_topic="Introduction to Algebra", # First topic from curriculum
            max_iterations=5 # Number of full Orchestrator -> Content -> Evaluator cycles
        ))
    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()