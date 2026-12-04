
from prompts import SYSTEM_PROMPT


class Conversation:

    def __init__(self):
        # Start conversation with the system prompt
        self.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

    def add_message(self, role, content):
        # Add a new message to conversation history
        self.messages.append({
            "role": role,
            "content": content
        })

        # Keep system prompt and last 10 messages
        self.messages = [self.messages[0]] + self.messages[-10:]

    def get_messages(self):
        return self.messages
