"""
Twilio handler for webhook and WebSocket audio streaming.
"""
import json
import base64
from typing import Optional
from fastapi import WebSocket, Request
from twilio.twiml.voice_response import VoiceResponse, Connect, Stream

from utils.config import SERVER_URL
from utils.audio_utils import ulaw2lin, lin2ulaw


class TwilioHandler:
    """Handles Twilio webhooks and WebSocket audio streaming."""
    
    def __init__(self, openai_handler):
        """
        Initialize Twilio handler.
        
        Args:
            openai_handler: OpenAIHandler instance
        """
        self.openai_handler = openai_handler
    
    def handle_incoming_call(self) -> str:
        """
        Handle incoming call webhook from Twilio.
        Returns TwiML to start audio streaming.
        
        Returns:
            TwiML XML string
        """
        response = VoiceResponse()
        
        # Create Stream instruction
        connect = Connect()
        # Convert HTTP/HTTPS URL to WebSocket URL
        ws_url = SERVER_URL.replace('https://', 'wss://').replace('http://', 'ws://')
        stream = Stream(url=f"{ws_url}/twilio/stream")
        connect.stream(stream)
        response.append(connect)
        
        return str(response)
    
    async def handle_stream(self, websocket: WebSocket, openai_handler):
        """
        Handle WebSocket audio stream from Twilio.
        
        Args:
            websocket: FastAPI WebSocket connection
            openai_handler: OpenAIHandler instance
        """
        await websocket.accept()
        
        try:
            # Initialize OpenAI Realtime API connection
            await openai_handler.connect_realtime_api()
            
            while True:
                # Receive message from Twilio
                data = await websocket.receive_text()
                message = json.loads(data)
                
                event_type = message.get('event')
                
                if event_type == 'connected':
                    print("✅ Twilio WebSocket connected")
                    # Send acknowledgment
                    await websocket.send_text(json.dumps({
                        "event": "connected"
                    }))
                
                elif event_type == 'start':
                    print("🎙️ Stream started - initializing conversation")
                    # Initialize conversation
                    openai_handler.reset_conversation_state()
                    # OpenAI connection should already be established
                
                elif event_type == 'media':
                    # Receive audio data from Twilio
                    payload = message.get('media', {}).get('payload')
                    if payload:
                        # Decode base64 audio (μ-law format)
                        audio_data = base64.b64decode(payload)
                        
                        # Convert μ-law to linear PCM (16-bit)
                        # Twilio sends μ-law, OpenAI expects PCM
                        pcm_audio = ulaw2lin(audio_data, 2)
                        
                        # Forward to OpenAI handler
                        response_audio = await self._process_with_openai(
                            pcm_audio, openai_handler
                        )
                        
                        if response_audio:
                            # Convert PCM back to μ-law for Twilio
                            ulaw_audio = lin2ulaw(response_audio, 2)
                            encoded_audio = base64.b64encode(ulaw_audio).decode('utf-8')
                            
                            # Send audio back to Twilio
                            await websocket.send_text(json.dumps({
                                "event": "media",
                                "media": {
                                    "payload": encoded_audio
                                }
                            }))
                
                elif event_type == 'stop':
                    print("🛑 Stream stopped - closing connections")
                    # Close OpenAI connection
                    await openai_handler.close_connection()
                    break
                
        except Exception as e:
            print(f"❌ Error in WebSocket stream: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Ensure OpenAI connection is closed
            try:
                await openai_handler.close_connection()
            except:
                pass
            await websocket.close()
    
    async def _process_with_openai(self, audio_data: bytes, openai_handler) -> Optional[bytes]:
        """
        Process audio with OpenAI Realtime API.
        
        Args:
            audio_data: PCM audio data
            openai_handler: OpenAIHandler instance
        
        Returns:
            Response audio data or None
        """
        try:
            # Send audio to OpenAI and get response
            response_audio = await openai_handler.handle_audio_stream(audio_data)
            return response_audio
        except Exception as e:
            print(f"❌ Error processing audio with OpenAI: {e}")
            return None

