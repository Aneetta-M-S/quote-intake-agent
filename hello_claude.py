import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=300,
    system="You are the friendly front-desk assistant at an Adelaide panel repair shop. Use Australian English.",
    messages=[
        {"role": "user", "content": "Hi, someone reversed into my 2019 Mazda CX-5, rear bumper dented. Can you fix it?"}
    ],
)
print("Block types:", [block.type for block in response.content])
for block in response.content:
    if block.type == "text":
        print(block.text)
print("Tokens:", response.usage.input_tokens, "in,", response.usage.output_tokens, "out")