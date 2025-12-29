import asyncio
from langchain_core.messages import HumanMessage

async def test_async_graph():
    print("Testing Async Graph Factory...")
    try:
        from agent.graph import get_async_jarvis_graph
        
        print("Initializing graph...")
        graph = await get_async_jarvis_graph()
        
        if graph is None:
            print("❌ Graph is None")
            return

        config = {"configurable": {"thread_id": "test_async_factory_1"}}
        inputs = {
            "messages": [HumanMessage(content="hello")],
            "next_action": "",
            "browser_contexts": {},
            "call_history": [],
            "error_count": 0
        }
        
        print("Invoking graph...")
        async for output in graph.astream(inputs, config=config, stream_mode="values"):
            if "messages" in output:
                print(f"Update: {output['messages'][-1].content}")
                
        print("✅ Async Factory test passed!")
        
    except Exception as e:
        print(f"❌ Async test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_async_graph())
