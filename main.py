"""
FastAPI application for AI Voice Appointment Agent.
"""
from fastapi import FastAPI, WebSocket, Request, Response
from fastapi.responses import PlainTextResponse
import uvicorn

from handlers.twilio_handler import TwilioHandler
from handlers.openai_handler import OpenAIHandler
from handlers.calendar_handler import CalendarHandler
from handlers.sms_handler import SMSHandler
from utils.config import SERVER_URL

# Initialize FastAPI app
app = FastAPI(
    title="AI Voice Appointment Agent",
    description="Voice-based appointment booking system for clinic",
    version="1.0.0"
)

# Initialize handlers (dependency injection)
calendar_handler = CalendarHandler()
sms_handler = SMSHandler()
openai_handler = OpenAIHandler(calendar_handler, sms_handler)
twilio_handler = TwilioHandler(openai_handler)


@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        Status dictionary
    """
    return {
        "status": "ok",
        "service": "AI Voice Appointment Agent"
    }


@app.post("/twilio/voice")
async def twilio_voice_webhook(request: Request):
    """
    Handle incoming call webhook from Twilio.
    
    Returns:
        TwiML response to start audio streaming
    """
    try:
        # Get TwiML response from handler
        twiml = twilio_handler.handle_incoming_call()
        return Response(content=twiml, media_type="application/xml")
    except Exception as e:
        print(f"Error handling Twilio voice webhook: {e}")
        return Response(
            content='<?xml version="1.0" encoding="UTF-8"?><Response><Say>Sorry, there was an error. Please try again later.</Say></Response>',
            media_type="application/xml"
        )


@app.websocket("/twilio/stream")
async def twilio_stream(websocket: WebSocket):
    """
    Handle WebSocket audio stream from Twilio.
    
    This endpoint receives audio from Twilio and forwards it to OpenAI,
    then sends the response back to Twilio.
    """
    await twilio_handler.handle_stream(websocket, openai_handler)


if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

