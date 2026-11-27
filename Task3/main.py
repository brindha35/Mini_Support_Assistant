
import json
from openai import OpenAI
from tools import get_customer, get_order_status



client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2:3b"



tools = [
    {
        "type": "function",
        "function": {
            "name": "get_customer",
            "description": "Get customer details using customer ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "integer",
                        "description": "The customer ID"
                    }
                },
                "required": ["customer_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Get order status using order ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "integer",
                        "description": "The order ID"
                    }
                },
                "required": ["order_id"]
            }
        }
    }
]



def execute_tool(tool_name, arguments):

    available_tools = {
        "get_customer": get_customer,
        "get_order_status": get_order_status
    }

    if tool_name not in available_tools:
        return {"error": "Unknown tool name"}

    try:
        parsed_arguments = json.loads(arguments)

        result = available_tools[tool_name](**parsed_arguments)

        return result

    except Exception as error:
        return {"error": str(error)}



def ask_question(question):

    messages = [
        {
            "role": "system",
            "content": "Use the available tools to answer customer and order questions. Call all necessary tools. Do not guess."
        },
        {
            "role": "user",
            "content": question
        }
    ]

    while True:

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools
        )

        assistant_message = response.choices[0].message

        if not assistant_message.tool_calls:
            return assistant_message.content

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name
            arguments = tool_call.function.arguments

            print(f"Tool: {tool_name} | Arguments: {arguments}")

            result = execute_tool(tool_name, arguments)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })



if __name__ == "__main__":

    question = "Which plan is customer 2 on and where is order 1042?"

    answer = ask_question(question)

    print("\nAnswer:", answer)
