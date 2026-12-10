"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# Step 3: Define the agent state type
class AgentState(TypedDict):
    contents: list  # list of types.Content (the conversation with Gemini)
    tools: list  # list of tool dicts (from MCP server)
    ai_calls: int  # counter for the 4-call limit
    steps: list  # list of step dicts (the "What I did" timeline)
    tool_results: list  # list of dicts with name and data (for citations)
    reply: str  # the model's final text answer
    input_tokens: int  # summed across all AI calls
    output_tokens: int  # summed across all AI calls
    total_tokens: int  # summed across all AI calls
    tool_calls: list  # temporary storage of the model's tool requests for routing


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Step 7: Get tools and initialize state
    tools = await list_tools(session)
    
    initial_state: AgentState = {
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_calls": [],
    }
    
    # Step 4: Define model_step node with closures
    async def model_step(state: AgentState) -> dict:
        """Call the model, increment AI calls counter, record the step."""
        result = await call_model(state["contents"], state["tools"])
        
        # CRITICAL: Increment ai_calls in the node, before routing
        new_ai_calls = state["ai_calls"] + 1
        
        # Append model's response unchanged (preserves thought signatures)
        new_contents = state["contents"] + [result["content"]]
        
        # Record this AI step
        new_steps = state["steps"] + [ai_step(new_ai_calls, result)]
        
        # Update token counts
        usage = result["usage_metadata"]
        new_input_tokens = state["input_tokens"] + usage["input_tokens"]
        new_output_tokens = state["output_tokens"] + usage["output_tokens"]
        new_total_tokens = state["total_tokens"] + usage["total_tokens"]
        
        # Extract reply text if present
        new_reply = result["text"] if result["text"] else state["reply"]
        
        # Store tool calls for routing
        new_tool_calls = result["tool_calls"]
        
        return {
            "contents": new_contents,
            "ai_calls": new_ai_calls,
            "steps": new_steps,
            "input_tokens": new_input_tokens,
            "output_tokens": new_output_tokens,
            "total_tokens": new_total_tokens,
            "reply": new_reply,
            "tool_calls": new_tool_calls,
        }
    
    # Step 5: Define execute_tools_node with closures (avoiding name collision)
    async def execute_tools_node(state: AgentState) -> dict:
        """Call each tool the model requested, record results, build tool reply."""
        calls_and_results = []
        new_tool_results = list(state["tool_results"])
        new_steps = list(state["steps"])
        
        for call in state["tool_calls"]:
            start_time = time.time()
            try:
                result = await call_tool(session, call.name, dict(call.args), asker_id)
            except Exception as e:
                result = e
            elapsed = round(time.time() - start_time, 2)
            
            # Store for citations
            new_tool_results.append({"name": call.name, "data": result})
            
            # Record this tool step (using imported helper)
            new_steps.append(tool_step(call.name, result, elapsed))
            
            # Save for tool reply message
            calls_and_results.append((call, result))
        
        # Build tool reply message for Gemini
        tool_msg = tool_reply(calls_and_results)
        new_contents = state["contents"] + [tool_msg]
        
        return {
            "contents": new_contents,
            "tool_results": new_tool_results,
            "steps": new_steps,
            "tool_calls": [],  # Clear for next routing check
        }
    
    # Step 6: Define routing edge (pure function, no state changes)
    def should_continue(state: AgentState) -> str:
        """Route to tools if the model requested tools AND we haven't hit the limit; otherwise end."""
        # Check both conditions
        has_tool_calls = bool(state["tool_calls"])
        under_limit = state["ai_calls"] < MAX_AI_CALLS
        
        if has_tool_calls and under_limit:
            return "tools"
        else:
            return END
    
    # Step 7: Build and run the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", execute_tools_node)
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")  # After tools, always return to model
    graph.set_entry_point("model")
    
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Step 8: Extract and return results
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
