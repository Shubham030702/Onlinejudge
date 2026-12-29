import asyncio

from app.ai.langchain.tool_calling import tool_calling


async def main():
    question = "Fetch the problem details for problem ID 6a4a55fa709135dce48b3d11. and provide the solution too..."

    response = await tool_calling(question)

    print("Final response:", response.content)


if __name__ == "__main__":
    asyncio.run(main())