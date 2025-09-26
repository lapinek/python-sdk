"""
Example client that demonstrates how to handle sampling requests from MCP servers.

This client connects to a server that makes sampling requests (like the sampling.py server)
and provides a sampling callback to handle those requests by simulating an LLM response.

To run this example:
1. Start the sampling server in one terminal:
   cd examples/snippets/servers
   uv run server sampling stdio

2. Run this client in another terminal:
   cd examples/snippets/clients
   python sampling_client.py
"""

import asyncio
import os
from typing import Any, Dict

from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from mcp.shared.context import RequestContext


class SamplingClient:
    """A client that handles sampling requests from MCP servers."""

    def __init__(self):
        """Initialize the sampling client."""
        self.session: ClientSession | None = None

    async def handle_sampling_request(
        self,
        context: RequestContext[ClientSession, None],
        params: types.CreateMessageRequestParams,
    ) -> types.CreateMessageResult:
        """
        Handle sampling requests from the server.

        This callback is invoked when the server calls session.create_message().
        It simulates an LLM by generating appropriate responses based on the request.

        Args:
            context: The request context containing session information
            params: The sampling request parameters including messages and options

        Returns:
            A CreateMessageResult with the generated response
        """
        print("\n🤖 Received sampling request:")
        print(f"   Max tokens: {params.maxTokens}")
        print(f"   Messages: {len(params.messages)}")

        # Extract the user message
        user_message = ""
        for message in params.messages:
            if message.role == "user" and isinstance(message.content, types.TextContent):
                user_message = message.content.text
                print(f"   User message: '{user_message}'")
                break

        # Generate a response based on the request
        response_text = self._generate_response(user_message)
        print(f"   Generated response: '{response_text}'")

        return types.CreateMessageResult(
            role="assistant",
            content=types.TextContent(type="text", text=response_text),
            model="sampling-client-simulator",
            stopReason="endTurn",
        )

    def _generate_response(self, user_message: str) -> str:
        """
        Generate a simulated LLM response based on the user message.

        This is a simple simulation - in a real implementation, this would
        call an actual LLM API like OpenAI, Anthropic, etc.

        Args:
            user_message: The message from the user

        Returns:
            A generated response string
        """
        # Simple pattern matching for demo purposes
        message_lower = user_message.lower()

        if "poem" in message_lower:
            if "love" in message_lower:
                return """Hearts that beat in perfect time,
Love's sweet rhythm, so sublime,
Two souls dancing, intertwined,
Forever yours, forever mine."""
            elif "nature" in message_lower:
                return """Whispers of the morning breeze,
Dancing through the ancient trees,
Sunlight paints the world anew,
Nature's canvas, pure and true."""
            elif "ocean" in message_lower or "sea" in message_lower:
                return """Waves that crash upon the shore,
Endless depths and so much more,
Ocean's song both wild and free,
Calling out eternally."""
            else:
                # Extract the topic from the message
                words = message_lower.split()
                topic = "life"  # default
                if "about" in words:
                    about_idx = words.index("about")
                    if about_idx + 1 < len(words):
                        topic = words[about_idx + 1]

                return f"""A {topic} so bright and clear,
Bringing joy throughout the year,
In simple words I speak to you,
Of {topic}'s wonder, pure and true."""

        elif "story" in message_lower:
            return "Once upon a time, in a digital realm, there lived a helpful AI assistant who loved to tell stories and answer questions with creativity and care."

        elif "joke" in message_lower:
            return "Why don't scientists trust atoms? Because they make up everything!"

        elif "question" in message_lower or "?" in user_message:
            return "That's a great question! Let me think about it and provide you with a thoughtful response based on what I know."

        else:
            return f"I understand you're asking about: '{user_message}'. Let me provide you with a helpful and creative response to address your request."

    async def connect_and_interact(self) -> None:
        """
        Connect to the sampling server and demonstrate tool usage.

        This method:
        1. Establishes connection to the sampling server
        2. Lists available tools
        3. Calls the generate_poem tool to trigger sampling
        """
        # Create server parameters for stdio connection
        # Note: This assumes the client is run from the project root
        server_params = StdioServerParameters(
            command="uv",
            args=["run", "server", "sampling", "stdio"],
            env={"UV_INDEX": os.environ.get("UV_INDEX", "")},
            cwd="examples/snippets",  # Set working directory to snippets
        )

        print("🔌 Connecting to sampling server...")

        try:
            async with stdio_client(server_params) as (read, write):
                # Create session with our sampling callback
                async with ClientSession(
                    read, write, sampling_callback=self.handle_sampling_request
                ) as session:
                    self.session = session

                    # Initialize the connection
                    await session.initialize()
                    print("✅ Connected successfully!")

                    # List available tools
                    tools_response = await session.list_tools()
                    print(f"\n📋 Available tools: {[tool.name for tool in tools_response.tools]}")

                    # Test the generate_poem tool with different topics
                    test_topics = ["love", "nature", "the ocean", "friendship"]

                    for topic in test_topics:
                        print(f"\n🎭 Requesting poem about '{topic}'...")

                        try:
                            result = await session.call_tool(
                                "generate_poem",
                                arguments={"topic": topic}
                            )

                            if result.isError:
                                print(f"❌ Error: {result.content[0].text if result.content else 'Unknown error'}")
                            else:
                                content = result.content[0]
                                if isinstance(content, types.TextContent):
                                    print(f"📝 Generated poem:\n{content.text}")

                        except Exception as e:
                            print(f"❌ Exception calling tool: {e}")

                        # Small delay between requests
                        await asyncio.sleep(1)

        except Exception as e:
            print(f"❌ Connection error: {e}")
            print("Make sure the sampling server is running:")
            print("  cd examples/snippets/servers")
            print("  uv run server sampling stdio")


async def main():
    """Main entry point for the sampling client."""
    print("🚀 Starting MCP Sampling Client Demo")
    print("=" * 50)

    client = SamplingClient()
    await client.connect_and_interact()

    print("\n✨ Demo completed!")


if __name__ == "__main__":
    asyncio.run(main())
