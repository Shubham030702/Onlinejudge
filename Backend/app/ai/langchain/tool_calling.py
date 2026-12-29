import json
from app.ai.tools.tools import get_problem_details,search_algorithm_knowledge
from app.ai.langchain.model import get_gemini_model
from langchain_core.messages import HumanMessage,SystemMessage,ToolMessage


gemini = get_gemini_model()

tools = [
    get_problem_details,
    search_algorithm_knowledge
]

llm_with_tools = gemini.bind_tools(tools)

tool_map = {
    "get_problem_details": get_problem_details,
    "search_algorithm_knowledge": search_algorithm_knowledge
}

async def execute_tool(tool_call):
    tool_name = tool_call["name"]
    tool_args = tool_call["args"]

    selected_tool = tool_map[tool_name]

    result = await selected_tool.ainvoke(tool_args)

    return result


async def tool_calling(prompt: str):
    messages = [
        SystemMessage(content = "You are a coding assistant who understands code"),
        HumanMessage(content = prompt)   
    ]
    
    ai_response = await llm_with_tools.ainvoke(messages)
    messages.append(ai_response)
    if ai_response.tool_calls:
        for tool_calls in ai_response.tool_calls:
            result = await execute_tool(tool_calls)
            messages.append(  
                ToolMessage(
                    content=json.dumps(result, default=str),
                    tool_call_id=tool_calls["id"]
                )       
            )
        final_response = await gemini.ainvoke(messages)    
        return final_response
    else:
        return ai_response
    