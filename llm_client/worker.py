import ollama
import asyncio

class LLM():
    def __init__(self):
        self.conversation_history = []

    async def chat(self, user_text):
        """Send user text to the LLM and return an async response."""
        if not user_text:
            return None
            
        print(f"💬 User: {user_text}")
        
        # Build request messages with short conversation history.
        messages = self.conversation_history.copy()
        messages.append({
            "role": "user",
            "content": user_text
        })
        
        # Run blocking SDK call in executor.
        loop = asyncio.get_event_loop()
        resp = await loop.run_in_executor(
            None,
            lambda: ollama.chat(
                model="yuii",
                messages=messages
            )
        )
        
        response_text = resp.message.content
        
        # Keep the last 10 turns (20 messages).
        self.conversation_history.append({"role": "user", "content": user_text})
        self.conversation_history.append({"role": "assistant", "content": response_text})
        
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]
        
        print(f"🤖 Yuii: {response_text}")
        return response_text