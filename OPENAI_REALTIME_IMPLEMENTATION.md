# OpenAI Realtime API Implementation Notes

## Overview

The OpenAI Realtime API integration in `handlers/openai_handler.py` and `handlers/twilio_handler.py` requires a complete WebSocket implementation. The current code provides the structure and function calling logic, but the actual WebSocket connection to OpenAI Realtime API needs to be implemented.

## What's Implemented

✅ Function calling logic (`create_appointment_function`)  
✅ System prompt configuration  
✅ Conversation state management  
✅ Integration with Calendar and SMS handlers  

## What Needs Implementation

❌ WebSocket connection to OpenAI Realtime API  
❌ Audio format conversion (μ-law ↔ PCM)  
❌ Real-time audio streaming  
❌ Event handling (session updates, function calls, etc.)  

## Implementation Guide

### 1. OpenAI Realtime API WebSocket

The Realtime API uses WebSocket connections. You'll need to:

```python
import websockets
import json

# Connect to OpenAI Realtime API
async with websockets.connect(
    "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview-2024-12-17",
    extra_headers={
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "OpenAI-Beta": "realtime=v1"
    }
) as websocket:
    # Send session configuration
    await websocket.send(json.dumps({
        "type": "session.update",
        "session": {
            "modalities": ["text", "audio"],
            "instructions": system_prompt,
            "tools": function_definitions,
            "tool_choice": "auto"
        }
    }))
    
    # Handle audio and events
    async for message in websocket:
        event = json.loads(message)
        # Process events...
```

### 2. Audio Format Conversion

Twilio sends μ-law audio, OpenAI expects PCM:

```python
import audioop

# Twilio → OpenAI (μ-law to PCM)
pcm_audio = audioop.ulaw2lin(twilio_audio, 2)  # 16-bit PCM

# OpenAI → Twilio (PCM to μ-law)
ulaw_audio = audioop.lin2ulaw(openai_audio, 2)
```

### 3. Event Handling

Handle different event types from OpenAI:

- `session.created`: Session initialized
- `conversation.item.created`: New conversation item
- `response.audio.delta`: Audio chunk received
- `response.audio.done`: Audio complete
- `response.function_call_arguments.done`: Function call ready
- `response.done`: Response complete

### 4. Function Calling

When OpenAI sends function call:

```python
if event["type"] == "response.function_call_arguments.done":
    function_name = event["function_call"]["name"]
    arguments = json.loads(event["function_call"]["arguments"])
    
    # Call your handler
    result = openai_handler.create_appointment_function(arguments)
    
    # Send result back to OpenAI
    await websocket.send(json.dumps({
        "type": "response.function_call_output",
        "function_call_id": event["function_call"]["id"],
        "output": json.dumps(result)
    }))
```

## Resources

- [OpenAI Realtime API Documentation](https://platform.openai.com/docs/guides/realtime)
- [OpenAI Realtime API Reference](https://platform.openai.com/docs/api-reference/realtime)
- [Twilio Media Streams](https://www.twilio.com/docs/voice/twiml/stream)

## Next Steps

1. Review OpenAI Realtime API documentation
2. Implement WebSocket connection in `openai_handler.py`
3. Complete audio streaming logic in `twilio_handler.py`
4. Test with real phone calls
5. Handle edge cases and errors

## Alternative Approach

If OpenAI Realtime API is not available, you could:
- Use OpenAI's regular API with Twilio's built-in STT/TTS
- Use a different real-time voice API
- Implement a hybrid approach

