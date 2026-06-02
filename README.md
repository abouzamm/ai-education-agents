# 🎓 AI Education Agents

An intelligent, multi-agent system for personalized adaptive learning powered by LangGraph. This framework creates dynamic learning journeys tailored to individual student profiles, learning preferences, and performance metrics.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-Latest-green.svg)
![Status](https://img.shields.io/badge/Status-Active-brightgreen.svg)

---

## 🚀 Overview

AI Education Agents is a sophisticated multi-agent orchestration system designed to revolutionize personalized learning. By leveraging AI agents and adaptive routing, the system automatically selects the best content modality and learning approach for each student based on their performance, preferences, and learning goals.

### Key Capabilities

- **🎯 Personalized Learning Paths**: Dynamically generates curricula adapted to each student's learning style and pace
- **🔄 Adaptive Content Routing**: Intelligently selects from 5 different content modalities (video, simulations, slides, images, text)
- **📊 Student Digital Twins**: Maintains comprehensive learner profiles tracking performance, preferences, and progress
- **🧠 Multi-Agent Orchestration**: Specialized agents handle orchestration, content creation, and evaluation
- **📈 Intelligent Feedback**: Evaluates student performance and automatically adjusts content difficulty and modality
- **🔁 Curriculum Management**: Supports multi-topic curricula with topic progression logic

---

## 🏗️ Architecture

The system uses a **LangGraph-based state machine** with five specialized agents working in concert:

```
┌─────────────────────────────────────────────────────────────────┐
│                    LEARNING JOURNEY FLOW                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│   ┌──────────────┐                                               │
│   │ ORCHESTRATOR │  ← Routes based on student profile & feedback│
│   └──────┬───────┘                                               │
│          │                                                        │
│   ┌──────┴────────────────────────────────────────┐              │
│   ▼       ▼        ▼         ▼        ▼                          │
│ ┌────┐┌────┐┌────┐┌────┐┌────┐                                 │
│ │VID││SIM ││SLIP││IMG ││TXT │  Content Creation Agents         │
│ └────┘└────┘└────┘└────┘└────┘                                 │
│   │       │        │         │        │                         │
│   └──────────────────────────┬─────────┘                        │
│                              ▼                                   │
│                        ┌───────────┐                            │
│                        │ EVALUATOR │  ← Assesses performance   │
│                        └─────┬─────┘                            │
│                              │                                   │
│                       Feedback ▶ Progress ▶ Next Iteration     │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

### Components

| Agent | Role | Responsibility |
|-------|------|-----------------|
| **Orchestrator** | Workflow Director | Routes students through curriculum, selects content modality, manages topic progression |
| **Video Agent** | Content Creator | Generates video-based learning content |
| **Simulation Agent** | Content Creator | Creates interactive simulation experiences |
| **Slide Deck Agent** | Content Creator | Produces presentation-style content |
| **Image Agent** | Content Creator | Generates visual learning materials |
| **Text Agent** | Content Creator | Creates text-based instructional content |
| **Evaluator** | Performance Analyst | Assesses student learning and provides adaptive feedback |
| **Student Digital Twin** | Profile Manager | Maintains learner state and history |

---

## 📋 Features

### Adaptive Content Selection
The system intelligently chooses content modalities based on:
- Student's learning preferences
- Prior performance on the topic
- Engagement patterns
- Current difficulty level

### Student Profiling
Each student has a **digital twin** that tracks:
- Learning preferences and modality preferences
- Prior performance metrics across topics
- Academic goals and curriculum progress
- Engagement history (time spent, completion rates)
- Completed topics

### Performance-Based Progression
The evaluator generates three types of feedback:
- **Advance** (Score ≥ 0.8): Student is ready for the next topic
- **Reinforce** (Score 0.6-0.8): Try different modality or deeper reinforcement
- **Reframe** (Score < 0.6): Foundational approach needed; restart with different modality

---

## 🛠️ Technical Stack

- **LangGraph**: Multi-agent orchestration and state management
- **Python 3.8+**: Core implementation language
- **Async/Await**: Concurrent agent execution
- **TypedDict**: Type-safe state schemas

---

## 📁 Project Structure

```
ai-education-agents/
├── main.py                          # Core workflow and graph compilation
├── state_schema.py                  # GraphState definition for state management
├── student_twin.py                  # Student profile and digital twin implementation
├── agents/
│   ├── orchestrator_agent.py        # Routing and curriculum orchestration
│   ├── evaluator_agent.py           # Performance evaluation and feedback
│   └── content_creation_agents.py   # All content modality agents
└── README.md                        # This file
```

---

## 🚀 Getting Started

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/ai-education-agents.git
   cd ai-education-agents
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install langgraph asyncio
   ```

### Basic Usage

```python
import asyncio
from main import run_learning_journey

async def main():
    # Start a learning journey for a student
    result = await run_learning_journey(
        student_id="student_001",
        initial_topic="Introduction to Algebra",
        max_iterations=10
    )
    
    # Access the final state
    print(f"Journey complete. Final state: {result}")
    print(f"Log: {result['log']}")

# Run the async function
if __name__ == "__main__":
    asyncio.run(main())
```

### Curriculum

The default curriculum includes:
1. Introduction to Algebra
2. Linear Equations
3. Quadratic Equations
4. Polynomials
5. Functions and Graphs

Easily customize by modifying the `CURRICULUM` list in `agents/orchestrator_agent.py`.

---

## 🎮 Example Learning Journey

Here's what a typical learning journey looks like:

```
[ORCHESTRATOR] Student: student_001, Current Topic: Introduction to Algebra, Iteration: 0
[ORCHESTRATOR] Received evaluation: advance
[VIDEO_AGENT] Generating content for topic: Introduction to Algebra
[EVALUATOR] Evaluating interaction for topic: Introduction to Algebra, student: student_001
[EVALUATOR] Feedback: advance - Excellent performance (score: 0.92). Ready for next topic.

[ORCHESTRATOR] Student: student_001, Current Topic: Linear Equations, Iteration: 1
[ORCHESTRATOR] Advancing to topic: Linear Equations
[SIMULATION_AGENT] Generating content for topic: Linear Equations
[EVALUATOR] Evaluating interaction for topic: Linear Equations, student: student_001
[EVALUATOR] Feedback: reinforce - Good effort (score: 0.72), but some areas need reinforcement.

[ORCHESTRATOR] Student: student_001, Current Topic: Linear Equations, Iteration: 2
[ORCHESTRATOR] Reinforcing/Reframing topic: Linear Equations. Attempt 1 for this topic.
[SLIDE_DECK_AGENT] Generating content for topic: Linear Equations
[EVALUATOR] Evaluating interaction for topic: Linear Equations, student: student_001
[EVALUATOR] Feedback: advance - Excellent performance (score: 0.85). Ready for next topic.
```

---

## 🔧 Configuration

### Tuning Parameters

Modify these values in `agents/orchestrator_agent.py`:

- **`MAX_ITERATIONS_PER_TOPIC`**: Maximum attempts per topic before forcing modality change (default: 3)
- **`max_iterations`**: Overall iteration limit in `run_learning_journey()` (default: 10)

### Student Profile Customization

Edit default profiles in `student_twin.py`:

```python
self.profiles[student_id] = {
    "learning_preferences": {"preferred_modality": "video", "difficulty_level": "medium"},
    "prior_performance_metrics": [],
    "academic_goals": ["master_calculus_101"],
    # ... other fields
}
```

---

## 🧪 How It Works

### 1. Orchestration Phase
The orchestrator examines the student's profile and evaluation feedback to decide:
- Whether to advance to the next topic
- Whether to reinforce current topic with a different modality
- Which content modality to present

### 2. Content Generation Phase
The selected content agent (video, simulation, etc.) generates appropriate learning material based on:
- Student ID and current topic
- Student learning preferences
- Difficulty level

### 3. Evaluation Phase
The evaluator assesses student performance using:
- Quiz scores
- Time spent on content
- Completion status
- Engagement patterns

### 4. Feedback Loop
Performance feedback is routed back to the orchestrator to inform the next iteration.

---

## 🎯 Use Cases

- **K-12 Education**: Personalized math and science learning
- **Corporate Training**: Adaptive professional development programs
- **Remedial Education**: Targeted intervention based on performance
- **Curriculum Experimentation**: A/B testing different pedagogical approaches
- **Learning Analytics**: Comprehensive student profile analysis

---

## 📊 Extensibility

### Adding New Content Modalities

1. Add a new agent function in `content_creation_agents.py`:
   ```python
   async def podcast_agent_node(state: GraphState) -> dict[str, any]:
       return await _base_content_generator(state, "podcast")
   ```

2. Register the agent in `main.py`:
   ```python
   PODCAST_AGENT_NODE = "podcast_content_agent"
   workflow.add_node(PODCAST_AGENT_NODE, podcast_agent_node)
   ```

3. Add to content node map and routing logic.

### Integrating Real LLMs

Replace mock functions in `content_creation_agents.py` with real LLM APIs:
- OpenAI GPT-4
- Anthropic Claude
- Google PaLM
- Or your own fine-tuned models

---

## 📈 Future Enhancements

- [ ] Database integration for persistent student profiles
- [ ] Real LLM integration for content generation
- [ ] Web dashboard for tracking student progress
- [ ] Parent/teacher notification system
- [ ] Real-time performance analytics
- [ ] Multi-language support
- [ ] Integration with learning management systems (LMS)
- [ ] Peer learning and collaboration features

---

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Enhanced evaluation metrics
- Better modality selection algorithms
- Curriculum expansion
- Performance optimizations
- Documentation improvements

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👨‍💻 Author

Created with ❤️ for transforming education through AI

---

## 📚 References

- [LangGraph Documentation](https://python.langchain.com/docs/langgraph)
- [Adaptive Learning Theory](https://en.wikipedia.org/wiki/Adaptive_learning)
- [Learning Sciences Research](https://www.learning-sciences.org/)

---

**Questions or feedback?** Feel free to open an issue or reach out!

⭐ If you find this project helpful, please give it a star!
