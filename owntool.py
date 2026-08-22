from langchain.tools import tool

@tool
def get_greeting(name : str) -> str:
    """Generate agreeting message for a user"""

    return f"Hello {name}, Welcome to the AI world!"

result = get_greeting.invoke({"name":"purvikaR"})

print(result)

print(get_greeting.name)
print(get_greeting.description)
print(get_greeting.args)