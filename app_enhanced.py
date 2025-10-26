"""
Enhanced Gradio App for BreatheEasy ReAct Agent - Assignment 4
Interactive interface with comprehensive features for testing personas and configurations
"""

import gradio as gr
import os
import json
from datetime import datetime
from dotenv import load_dotenv

from react_agent import ReActAgent
from personas import get_persona, PERSONAS, list_personas

# Load environment variables
load_dotenv()

# Global state
current_agent = None
current_config = {"persona": None, "temperature": None, "model": None}
conversation_history = []
experiment_log = []


def create_agent(persona_key, temperature, model_name, top_p, max_iterations):
    """Create agent with selected configuration"""
    global current_agent, current_config

    try:
        persona_config = get_persona(persona_key)
        current_agent = ReActAgent(
            persona_name=persona_config["name"],
            system_prompt=persona_config["system_prompt"],
            model_name=model_name,
            temperature=temperature,
            top_p=top_p,
            max_iterations=int(max_iterations)
        )

        current_config = {
            "persona": persona_config["name"],
            "persona_key": persona_key,
            "temperature": temperature,
            "model": model_name,
            "top_p": top_p,
            "max_iterations": max_iterations
        }

        status_msg = f"""✅ **Agent Created Successfully!**

**Configuration:**
- **Persona:** {persona_config['name']}
- **Model:** {model_name}
- **Temperature:** {temperature}
- **Top-P:** {top_p}
- **Max Iterations:** {max_iterations}

Ready to chat! Ask me anything about BreatheEasy's services.
"""

        return status_msg, get_agent_info_markdown()

    except Exception as e:
        return f"❌ **Error creating agent:** {str(e)}", get_agent_info_markdown()


def chat(message, history):
    """Chat with the agent"""
    global current_agent, conversation_history, experiment_log

    if current_agent is None:
        return "⚠️ **Please create an agent first** by selecting a persona and clicking 'Create Agent'"

    if not message.strip():
        return "Please enter a message."

    try:
        # Record start time
        start_time = datetime.now()

        # Get response from agent
        response = current_agent.run(message)

        # Record end time
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        # Log the interaction
        interaction_log = {
            "timestamp": start_time.isoformat(),
            "config": current_config.copy(),
            "user_message": message,
            "agent_response": response,
            "duration_seconds": duration
        }

        conversation_history.append(interaction_log)
        experiment_log.append(interaction_log)

        return response

    except Exception as e:
        error_msg = f"❌ **Error:** {str(e)}\n\nPlease try again or create a new agent."
        print(f"Chat error: {e}")
        return error_msg


def get_agent_info_markdown():
    """Get current agent information as markdown"""
    global current_config

    if current_config["persona"] is None:
        return "### ℹ️ No Agent Created\n\nPlease configure and create an agent to start chatting."

    return f"""### 🤖 Current Agent Configuration

**Persona:** {current_config['persona']}
**Model:** {current_config['model']}
**Temperature:** {current_config['temperature']}
**Top-P:** {current_config['top_p']}
**Max Iterations:** {current_config['max_iterations']}

---
**Status:** ✅ Active and ready
"""


def clear_conversation():
    """Clear conversation history"""
    global conversation_history
    conversation_history = []
    return None, "Conversation cleared!"


def get_conversation_stats():
    """Get statistics about current conversation"""
    global conversation_history

    if not conversation_history:
        return "No conversations yet."

    total_interactions = len(conversation_history)
    avg_duration = sum(log["duration_seconds"] for log in conversation_history) / total_interactions

    stats = f"""### 📊 Conversation Statistics

**Total Interactions:** {total_interactions}
**Average Response Time:** {avg_duration:.2f} seconds
**Current Configuration:** {current_config['persona']}
"""
    return stats


def export_logs():
    """Export conversation logs as JSON"""
    global conversation_history

    if not conversation_history:
        return "No logs to export."

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"conversation_log_{timestamp}.json"

    try:
        with open(filename, 'w') as f:
            json.dump(conversation_history, f, indent=2)
        return f"✅ Logs exported to: {filename}"
    except Exception as e:
        return f"❌ Error exporting logs: {str(e)}"


def get_experiment_summary():
    """Get summary of all experiments run"""
    global experiment_log

    if not experiment_log:
        return "No experiments run yet."

    # Group by persona
    persona_counts = {}
    for log in experiment_log:
        persona = log["config"].get("persona", "Unknown")
        persona_counts[persona] = persona_counts.get(persona, 0) + 1

    summary = "### 🧪 Experiment Summary\n\n"
    summary += f"**Total Interactions:** {len(experiment_log)}\n\n"
    summary += "**Interactions by Persona:**\n"
    for persona, count in sorted(persona_counts.items()):
        summary += f"- {persona}: {count} interactions\n"

    return summary


def get_persona_description(persona_key):
    """Get detailed description of selected persona"""
    try:
        persona = get_persona(persona_key)

        # Extract persona type and prompt type
        parts = persona_key.split('_')
        persona_type = parts[0].capitalize()
        prompt_type = ' '.join(parts[1:]).replace('_', '-').title()

        descriptions = {
            "Friendly": """
**🌟 Friendly Wellness Advisor**

This persona provides a warm, empathetic, and conversational experience:
- Focuses on health and wellness benefits
- Shows genuine care for customer concerns
- Uses encouraging and positive language
- Great for customers with health concerns or emotional support needs
""",
            "Expert": """
**🔬 Professional Health Expert**

This persona delivers scientific and authoritative guidance:
- Uses technical and medical terminology
- References certifications and research
- Provides detailed, comprehensive explanations
- Best for customers wanting technical information
""",
            "Cautious": """
**🔍 Cautious Service Guide**

This persona takes a careful, thorough approach:
- Asks clarifying questions before proceeding
- Conservative in promises
- Detail-oriented and methodical
- Ideal for complex situations requiring clarification
"""
        }

        prompt_descriptions = {
            "Zero-Shot": "**Zero-Shot:** Basic instructions without examples",
            "Few-Shot": "**Few-Shot:** Includes example reasoning patterns",
            "Cot": "**Chain-of-Thought:** Explicit step-by-step reasoning"
        }

        base_desc = descriptions.get(persona_type, "")
        prompt_desc = prompt_descriptions.get(prompt_type, "")

        return f"""{base_desc}

**Prompt Engineering Approach:**
{prompt_desc}

---
**Full Name:** {persona['name']}
"""

    except Exception as e:
        return f"Error loading persona description: {str(e)}"


# Custom CSS for better styling
custom_css = """
.gradio-container {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.header {
    text-align: center;
    padding: 30px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 15px;
    margin-bottom: 20px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.config-panel {
    background: #f8f9fa;
    padding: 20px;
    border-radius: 10px;
    margin-bottom: 15px;
}

.info-box {
    background: #e7f3ff;
    border-left: 4px solid #2196F3;
    padding: 15px;
    margin: 10px 0;
    border-radius: 5px;
}

.success-box {
    background: #d4edda;
    border-left: 4px solid #28a745;
    padding: 15px;
    margin: 10px 0;
    border-radius: 5px;
}

.warning-box {
    background: #fff3cd;
    border-left: 4px solid #ffc107;
    padding: 15px;
    margin: 10px 0;
    border-radius: 5px;
}
"""

# Build interface
with gr.Blocks(title="BreatheEasy ReAct Agent - Assignment 4", css=custom_css, theme=gr.themes.Soft()) as demo:

    # Header
    gr.Markdown("""
    <div class="header">
        <h1>🌿 BreatheEasy ReAct Agent</h1>
        <h3>Custom ReAct Agent with Multiple Personas</h3>
        <p><strong>Assignment 4 - EECE 503P | Hassan Khalil (202300935)</strong></p>
    </div>
    """)

    gr.Markdown("""
    ## 📖 About This Implementation

    This is a **custom ReAct (Reasoning and Acting) agent** built with **LangGraph** for BreatheEasy,
    an eco-friendly home cleaning service specializing in allergen-safe cleaning.

    ### ✨ Key Features:
    - ✅ **Manual ReAct Loop:** Implemented from scratch (no pre-built executors)
    - ✅ **3 Personas:** Friendly Advisor, Health Expert, Cautious Guide
    - ✅ **3 Prompt Types:** Zero-Shot, Few-Shot, Chain-of-Thought
    - ✅ **5 Custom Tools:** Search services, check availability, product info, record leads, feedback
    - ✅ **Configurable:** Temperature, model, top-p, max iterations

    ### 🔄 ReAct Flow:
    `THINK → DECIDE → ACT → OBSERVE → RESPOND`

    ---
    """)

    with gr.Row():
        # Left Column - Configuration
        with gr.Column(scale=1):
            gr.Markdown("## 🎛️ Agent Configuration")

            with gr.Group():
                gr.Markdown("### Select Persona")

                persona_dropdown = gr.Dropdown(
                    choices=[
                        ("👋 Friendly Wellness Advisor (Zero-Shot)", "friendly_zero_shot"),
                        ("👋 Friendly Wellness Advisor (Few-Shot)", "friendly_few_shot"),
                        ("👋 Friendly Wellness Advisor (Chain-of-Thought)", "friendly_cot"),
                        ("🔬 Professional Health Expert (Zero-Shot)", "expert_zero_shot"),
                        ("🔬 Professional Health Expert (Few-Shot)", "expert_few_shot"),
                        ("🔬 Professional Health Expert (Chain-of-Thought)", "expert_cot"),
                        ("🔍 Cautious Service Guide (Zero-Shot)", "cautious_zero_shot"),
                        ("🔍 Cautious Service Guide (Few-Shot)", "cautious_few_shot"),
                        ("🔍 Cautious Service Guide (Chain-of-Thought)", "cautious_cot"),
                    ],
                    value="friendly_few_shot",
                    label="Persona & Prompt Type",
                    info="Choose the agent's personality and reasoning approach"
                )

                persona_info = gr.Markdown(
                    get_persona_description("friendly_few_shot"),
                    label="Persona Details"
                )

                persona_dropdown.change(
                    fn=get_persona_description,
                    inputs=[persona_dropdown],
                    outputs=[persona_info]
                )

            with gr.Group():
                gr.Markdown("### LLM Configuration")

                model_dropdown = gr.Dropdown(
                    choices=["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
                    value="gpt-4o-mini",
                    label="Model",
                    info="gpt-4o-mini is recommended (faster & cheaper)"
                )

                temperature_slider = gr.Slider(
                    minimum=0.0,
                    maximum=2.0,
                    value=0.7,
                    step=0.1,
                    label="Temperature",
                    info="0 = Focused & Deterministic | 2 = Very Creative"
                )

                top_p_slider = gr.Slider(
                    minimum=0.0,
                    maximum=1.0,
                    value=1.0,
                    step=0.05,
                    label="Top-P (Nucleus Sampling)",
                    info="Controls diversity of responses"
                )

                max_iterations = gr.Slider(
                    minimum=1,
                    maximum=10,
                    value=5,
                    step=1,
                    label="Max Iterations",
                    info="Maximum reasoning loops before responding"
                )

            create_btn = gr.Button("🚀 Create Agent", variant="primary", size="lg")

            status_display = gr.Markdown("### ℹ️ No Agent Created")
            agent_info_display = gr.Markdown(get_agent_info_markdown())

            create_btn.click(
                fn=create_agent,
                inputs=[persona_dropdown, temperature_slider, model_dropdown, top_p_slider, max_iterations],
                outputs=[status_display, agent_info_display]
            )

        # Right Column - Chat Interface
        with gr.Column(scale=2):
            gr.Markdown("## 💬 Chat with Agent")

            chatbot = gr.ChatInterface(
                fn=chat,
                examples=[
                    "What services do you offer?",
                    "I have severe allergies to dust and pet dander. Can you help me?",
                    "What cleaning products do you use? I'm worried about harsh chemicals.",
                    "Do you service the downtown area?",
                    "I'd like to schedule a deep cleaning for next week",
                    "Tell me about your allergy-safe protocols",
                    "Are your products safe for children and pets?",
                    "How much does a move-out cleaning cost?"
                ],
                type="messages",
                chatbot=gr.Chatbot(height=500, type="messages")
            )

    # Additional Features
    with gr.Accordion("📊 Conversation Statistics & Logs", open=False):
        with gr.Row():
            with gr.Column():
                stats_btn = gr.Button("📈 View Statistics")
                stats_display = gr.Markdown("No statistics yet.")
                stats_btn.click(fn=get_conversation_stats, outputs=[stats_display])

            with gr.Column():
                export_btn = gr.Button("💾 Export Logs")
                export_status = gr.Markdown("")
                export_btn.click(fn=export_logs, outputs=[export_status])

    with gr.Accordion("🧪 Experiment Tracking", open=False):
        experiment_btn = gr.Button("🔬 View Experiment Summary")
        experiment_display = gr.Markdown("No experiments run yet.")
        experiment_btn.click(fn=get_experiment_summary, outputs=[experiment_display])

    # Information Section
    gr.Markdown("""
    ---

    ## 🛠️ Available Tools

    The agent has access to these tools to help customers:

    1. **search_services** - Search for cleaning services by type
    2. **check_availability** - Check service coverage by location
    3. **get_product_info** - Get details about cleaning products
    4. **record_customer_interest** - Collect customer leads
    5. **record_feedback** - Log unanswered questions

    ---

    ## 📋 Assignment Requirements Met

    | Requirement | Status | Implementation |
    |------------|--------|----------------|
    | **Use-case summary** | ✅ | BreatheEasy eco-friendly cleaning service |
    | **Manual ReAct loop** | ✅ | Custom implementation with LangGraph state machine |
    | **Multiple personas** | ✅ | 3 personas (Friendly, Expert, Cautious) |
    | **Prompt engineering** | ✅ | Zero-Shot, Few-Shot, Chain-of-Thought variants |
    | **Configuration testing** | ✅ | Temperature, model, top-p, max iterations |
    | **Tool integration** | ✅ | 5 custom tools for business operations |
    | **Framework** | ✅ | LangGraph (no pre-built executors) |

    ---

    ## 📚 How to Use

    1. **Select a Persona:** Choose from 9 different configurations (3 personas × 3 prompt types)
    2. **Configure LLM:** Adjust temperature, model, top-p, and max iterations
    3. **Create Agent:** Click "Create Agent" to initialize
    4. **Start Chatting:** Ask questions about BreatheEasy's services
    5. **Experiment:** Try different configurations to compare results
    6. **Track Progress:** View statistics and export logs

    ---

    ## 🎓 About the Project

    **Student:** Hassan Khalil
    **ID:** 202300935
    **Course:** EECE 503P - Fall 2025-26
    **Framework:** LangGraph
    **Assignment:** Custom ReAct Agent with Personas

    **GitHub:** [View Source Code](https://github.com/hassankhalil98/Custom-ReAct-Agent-with-Personas)

    ---

    **Note:** This agent requires an OpenAI API key. Make sure your `.env` file contains `OPENAI_API_KEY=your_key_here`
    """)


if __name__ == "__main__":
    print("\n" + "="*80)
    print("  BreatheEasy ReAct Agent - Assignment 4")
    print("  Hassan Khalil (202300935) - EECE 503P")
    print("="*80 + "\n")

    # Check for API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("WARNING: OPENAI_API_KEY not found in environment!")
        print("Please create a .env file with: OPENAI_API_KEY=your_key_here")
        print("\nThe app will still launch, but will fail when trying to chat.")
        print("="*80 + "\n")
    else:
        print("SUCCESS: API Key loaded successfully")
        print(f"   Key preview: {api_key[:20]}...")
        print("="*80 + "\n")

    print("Launching Enhanced Gradio Interface...")
    print("   - Navigate to the URL shown below")
    print("   - Create an agent by selecting a persona")
    print("   - Start chatting to test the ReAct agent")
    print("="*80 + "\n")

    demo.launch(
        share=False,  # Set to True to create a public link
        server_name="127.0.0.1",
        server_port=None,  # Auto-find available port
        show_error=True,
        inbrowser=True  # Automatically open in browser
    )
