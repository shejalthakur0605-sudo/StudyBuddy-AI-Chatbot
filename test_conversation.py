from conversation import Conversation

conversation = Conversation()

# Add 15 test messages
for i in range(1, 16):
    conversation.add_message("user", f"Test question {i}")

print("Total messages:", len(conversation.get_messages()))
print("First message role:", conversation.get_messages()[0]["role"])
print("Last 10 messages:")

for message in conversation.get_messages()[1:]:
    print(message["content"])