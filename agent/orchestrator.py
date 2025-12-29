import logging
from langchain_core.messages import HumanMessage
from agent.graph import agent_graph

logger = logging.getLogger("Orchestrator")

class Orchestrator:
    """
    LangGraph Orchestrator
    Routes user queries through the Agent Graph (Supervisor -> Tools/Chat).
    """

    def __init__(self):
        logger.info("Initializing LangGraph Orchestrator...")
        self.graph = agent_graph

    def process_query(self, user_input: str, history: list = None):
        """
        Process a user query through the graph.
        Returns:
            - response (str): The final answer
            - intent_data (dict): Legacy compatible intent info (optional/mocked)
        """
        user_input = user_input.strip()
        if not user_input:
            return "I didn't catch that.", {"intent": "UNKNOWN"}

        logger.info(f"Processing: '{user_input}'")
        
        try:
            # 1. Run Graph
            initial_state = {"messages": [HumanMessage(content=user_input)], "next": ""}
            final_response = "I'm thinking..."
            
            # We iterate through the stream to get the final message
            for event in self.graph.stream(initial_state):
                for node, value in event.items():
                    # Check if this node produced a message
                    if "messages" in value and value["messages"]:
                        # Capture the last content produced
                        final_response = value["messages"][-1].content
                        
            return final_response, {"intent": "LANGGRAPH_PROCESSED"}

        except Exception as e:
            logger.error(f"Graph Execution Error: {e}")
            return f"Error: {e}", {"intent": "ERROR"}

    def clear_context(self):
        pass # Graph is stateless per query for now
