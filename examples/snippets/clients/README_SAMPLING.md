# MCP Sampling Client Example

This directory contains an example client (`sampling_client.py`) that demonstrates how to handle sampling requests from MCP servers.

## What is Sampling?

In the Model Context Protocol (MCP), **sampling** refers to the ability for servers to request LLM completions from clients. This is useful when:

- A server needs to generate content using an LLM (like poems, stories, or responses)
- The server doesn't have direct access to an LLM API
- The client has access to LLM capabilities that the server wants to use

## How It Works

1. **Server Side**: A server calls `session.create_message()` with a prompt
2. **Client Side**: The client receives this request via a `sampling_callback`
3. **LLM Integration**: The client processes the request (typically by calling an LLM API)
4. **Response**: The client returns a `CreateMessageResult` with the generated content

## Running the Example

### Step 1: Start the Sampling Server

In one terminal, start the sampling server:

```bash
cd examples/snippets/servers
uv run server sampling stdio
```

### Step 2: Run the Sampling Client

In another terminal, run the client from the project root:

```bash
# From the project root directory
uv run python examples/snippets/clients/sampling_client.py
```

## Code Structure

### Key Components

1. **Sampling Callback**: The `handle_sampling_request` method that processes sampling requests
2. **Response Generation**: The `_generate_response` method that simulates LLM responses
3. **Server Connection**: Standard MCP client connection with the sampling callback registered

### Example Sampling Callback

```python
async def handle_sampling_request(
    self,
    context: RequestContext[ClientSession, None],
    params: types.CreateMessageRequestParams,
) -> types.CreateMessageResult:
    # Extract the user message
    user_message = params.messages[0].content.text

    # Generate response (in real use, call LLM API here)
    response_text = self._generate_response(user_message)

    return types.CreateMessageResult(
        role="assistant",
        content=types.TextContent(type="text", text=response_text),
        model="your-model-name",
        stopReason="endTurn",
    )
```

## Real-World Usage

In a production environment, you would:

1. **Replace the simulation**: Instead of the simple `_generate_response` method, call a real LLM API (OpenAI, Anthropic, etc.)
2. **Handle errors**: Add proper error handling for API failures
3. **Add authentication**: Include API keys and authentication for LLM services
4. **Support streaming**: Implement streaming responses for better user experience

### Example with OpenAI

```python
import openai

async def handle_sampling_request(self, context, params):
    # Extract message
    user_message = params.messages[0].content.text

    # Call OpenAI API
    response = await openai.ChatCompletion.acreate(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": user_message}],
        max_tokens=params.maxTokens
    )

    return types.CreateMessageResult(
        role="assistant",
        content=types.TextContent(
            type="text",
            text=response.choices[0].message.content
        ),
        model="gpt-3.5-turbo",
        stopReason="endTurn",
    )
```

## Testing

The example client automatically tests the sampling functionality by:

1. Connecting to the sampling server
2. Calling the `generate_poem` tool with different topics
3. Handling the sampling requests that the server makes
4. Displaying the generated poems

## Related Examples

- `stdio_client.py`: Basic client example with sampling callback
- `../servers/sampling.py`: The sampling server that this client connects to
- `../../clients/simple-chatbot/`: Full chatbot implementation with LLM integration
