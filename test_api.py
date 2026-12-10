# Test script for Anthropic API using Claude Haiku 5.5 model
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()    

message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=50,
    messages=[{"role": "user", "content": "Say hello in five words"}]
)
print(message.content[0].text)

