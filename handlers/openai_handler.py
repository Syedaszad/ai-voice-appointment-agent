"""
OpenAI GPT-4o Realtime API handler for voice conversation and function calling.
"""
import json
import base64
import asyncio
try:
    import websockets
except ImportError:
    print("⚠️ websockets library not found. Installing...")
    import subprocess
    subprocess.check_call(["pip", "install", "websockets"])
    import websockets
from typing import Dict, Optional, Callable, AsyncGenerator
from openai import OpenAI

from utils.config import (
    OPENAI_API_KEY,
    DOCTORS,
    CLINIC_TIMEZONE,
    CLINIC_HOURS,
    APPOINTMENT_DURATION_MINUTES,
)


class OpenAIHandler:
    """Handles GPT-4o Realtime API for voice conversation and function calling."""
    
    def __init__(self, calendar_handler, sms_handler):
        """
        Initialize OpenAI handler with dependencies.
        
        Args:
            calendar_handler: CalendarHandler instance
            sms_handler: SMSHandler instance
        """
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.calendar_handler = calendar_handler
        self.sms_handler = sms_handler
        
        # Conversation state tracking
        self.conversation_state = {
            "first_name": None,
            "last_name": None,
            "doctor": None,
            "date": None,
            "time": None,
            "phone": None,
            "email": None
        }
        
        # System prompt
        self.system_prompt = self._build_system_prompt()
        
        # Realtime API connection
        self.connection = None
        self.websocket = None
        self.audio_queue = None
        self.response_audio_queue = None
        self.is_connected = False
        self.session_id = None
    
    def _ensure_queues(self):
        """Ensure async queues are initialized."""
        if self.response_audio_queue is None:
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            self.response_audio_queue = asyncio.Queue()
    
    def _build_system_prompt(self) -> str:
        """
        Build system prompt for GPT-4o.
        
        Returns:
            System prompt string
        """
        doctors_list = "\n".join([f"- {doctor}" for doctor in DOCTORS])
        
        prompt = f"""You are a professional appointment booking agent for a medical clinic.

DOCTORS AVAILABLE:
{doctors_list}

CLINIC HOURS:
- Monday to Friday: 9:00 AM - 5:00 PM (Pacific Time)
- Saturday and Sunday: CLOSED (no appointments)

APPOINTMENT DURATION: {APPOINTMENT_DURATION_MINUTES} minutes

YOUR TASK:
Collect the following 7 pieces of information from the caller:
1. First name
2. Last name
3. Doctor name (must be from the list above, or accept "any doctor")
4. Appointment date (format: YYYY-MM-DD)
5. Appointment time (format: HH:MM in 24-hour format, clinic timezone: {CLINIC_TIMEZONE})
6. Phone number (E.164 format: +1234567890)
7. Email address

CONVERSATION RULES:
- Use a professional, friendly, and warm tone
- Speak naturally and conversationally
- Confirm the caller's first name and last name before proceeding to collect other details
- If the caller requests "any doctor", accept it and proceed
- If the caller provides an invalid time (past date, weekend, outside clinic hours), politely explain the issue and suggest the earliest available time
- If a time slot is busy, suggest alternative times within ±30 minutes
- Be patient and helpful
- Once you have all 7 fields, call the create_appointment function

FUNCTION CALLING:
- When all 7 fields are collected, automatically call the create_appointment function
- Do not ask for confirmation - proceed directly to function call
- After the function call succeeds, confirm the appointment verbally to the caller

ERROR HANDLING:
- If appointment creation fails, inform the caller politely and suggest they call back later
- Always be professional and helpful, even when errors occur"""
        
        return prompt
    
    def _get_function_definitions(self) -> list:
        """
        Get function definitions for GPT-4o Realtime API function calling.
        
        Returns:
            List of function definitions in Realtime API format
        """
        return [
            {
                "type": "function",
                "name": "create_appointment",
                "description": "Creates an appointment in the clinic calendar and sends SMS confirmation. Call this when you have collected all 7 required fields: first_name, last_name, doctor, date, time, phone, and email.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "first_name": {
                            "type": "string",
                            "description": "Patient's first name"
                        },
                        "last_name": {
                            "type": "string",
                            "description": "Patient's last name"
                        },
                        "doctor": {
                            "type": "string",
                            "description": "Doctor name from the available list, or 'any doctor'"
                        },
                        "date": {
                            "type": "string",
                            "description": "Appointment date in YYYY-MM-DD format"
                        },
                        "time": {
                            "type": "string",
                            "description": "Appointment time in HH:MM format (24-hour)"
                        },
                        "phone": {
                            "type": "string",
                            "description": "Patient's phone number in E.164 format (e.g., +1234567890)"
                        },
                        "email": {
                            "type": "string",
                            "description": "Patient's email address"
                        }
                    },
                    "required": ["first_name", "last_name", "doctor", "date", "time", "phone", "email"]
                }
            }
        ]
    
    def create_appointment_function(self, arguments: Dict) -> Dict:
        """
        Handle create_appointment function call from GPT-4o.
        
        Args:
            arguments: Function arguments containing appointment details
        
        Returns:
            Dictionary with appointment creation result
        """
        try:
            # Update conversation state
            self.conversation_state.update(arguments)
            
            # Check availability first
            is_available, alternatives = self.calendar_handler.check_availability(
                arguments['date'],
                arguments['time'],
                arguments['doctor']
            )
            
            if not is_available:
                if alternatives:
                    alternatives_str = ", ".join(alternatives)
                    return {
                        "status": "unavailable",
                        "message": f"The requested time is not available. Alternative times: {alternatives_str}",
                        "alternatives": alternatives
                    }
                else:
                    return {
                        "status": "unavailable",
                        "message": "The requested time is not available. Please choose a different time during clinic hours (Monday-Friday, 9 AM - 5 PM)."
                    }
            
            # Create appointment in calendar
            calendar_result = self.calendar_handler.create_appointment(arguments)
            
            if calendar_result['status'] != 'success':
                return {
                    "status": "error",
                    "message": "Failed to create appointment. Please try calling back later."
                }
            
            # Send SMS confirmation
            sms_result = self.sms_handler.send_confirmation(arguments)
            
            # Return success (even if SMS fails, appointment is created)
            return {
                "status": "success",
                "message": f"Appointment confirmed with {arguments['doctor']} on {calendar_result['date']} at {calendar_result['time']}.",
                "appointment": calendar_result,
                "sms_sent": sms_result['status'] == 'success'
            }
            
        except Exception as e:
            print(f"Error in create_appointment_function: {e}")
            return {
                "status": "error",
                "message": "An error occurred while creating the appointment. Please try calling back later."
            }
    
    async def connect_realtime_api(self):
        """
        Establish WebSocket connection to OpenAI Realtime API.
        """
        if self.is_connected and self.websocket:
            return
        
        # Ensure queues are initialized
        self._ensure_queues()
        
        try:
            # OpenAI Realtime API WebSocket URL
            url = f"wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview-2024-12-17"
            headers = {
                "Authorization": f"Bearer {OPENAI_API_KEY}",
                "OpenAI-Beta": "realtime=v1"
            }
            
            # Connect to OpenAI Realtime API
            self.websocket = await websockets.connect(url, extra_headers=headers)
            self.is_connected = True
            
            # Send session update with system prompt and functions
            session_update = {
                "type": "session.update",
                "session": {
                    "modalities": ["text", "audio"],
                    "instructions": self.system_prompt,
                    "voice": "alloy",
                    "input_audio_format": "pcm16",
                    "output_audio_format": "pcm16",
                    "input_audio_transcription": {
                        "model": "whisper-1"
                    },
                    "turn_detection": {
                        "type": "server_vad",
                        "threshold": 0.5,
                        "prefix_padding_ms": 300,
                        "silence_duration_ms": 500
                    },
                    "tools": self._get_function_definitions(),
                    "tool_choice": "auto",
                    "temperature": 0.8,
                    "max_response_output_tokens": 4096
                }
            }
            
            await self.websocket.send(json.dumps(session_update))
            
            # Start listening for responses
            asyncio.create_task(self._listen_for_responses())
            
            print("✅ Connected to OpenAI Realtime API")
            
        except Exception as e:
            print(f"❌ Error connecting to OpenAI Realtime API: {e}")
            self.is_connected = False
            raise
    
    async def _listen_for_responses(self):
        """
        Listen for messages from OpenAI Realtime API.
        """
        try:
            async for message in self.websocket:
                data = json.loads(message)
                message_type = data.get("type")
                
                # Handle different message types
                if message_type == "session.created":
                    self.session_id = data.get("session", {}).get("id")
                    print(f"✅ Session created: {self.session_id}")
                
                elif message_type == "response.audio_transcript.delta":
                    # Audio transcript delta (for debugging)
                    pass
                
                elif message_type == "response.audio_transcript.done":
                    # Full transcript available
                    transcript = data.get("transcript", "")
                    if transcript:
                        print(f"AI said: {transcript}")
                
                elif message_type == "response.audio.delta":
                    # Audio response chunk
                    audio_data = data.get("delta", "")
                    if audio_data:
                        # Decode base64 audio
                        audio_bytes = base64.b64decode(audio_data)
                        await self.response_audio_queue.put(audio_bytes)
                
                elif message_type == "response.audio.done":
                    # Audio response complete
                    pass
                
                elif message_type == "conversation.item.input_audio_transcription.completed":
                    # User's speech transcribed
                    transcript = data.get("transcript", "")
                    if transcript:
                        print(f"User said: {transcript}")
                
                elif message_type == "conversation.item.function_call":
                    # Function call from OpenAI
                    await self._handle_function_call(data)
                
                elif message_type == "error":
                    error = data.get("error", {})
                    print(f"❌ OpenAI API error: {error}")
                
        except websockets.exceptions.ConnectionClosed:
            print("⚠️ OpenAI WebSocket connection closed")
            self.is_connected = False
        except Exception as e:
            print(f"❌ Error listening to OpenAI: {e}")
            self.is_connected = False
    
    async def _handle_function_call(self, data: Dict):
        """
        Handle function call from OpenAI.
        
        Args:
            data: Function call message from OpenAI
        """
        try:
            item_id = data.get("item_id")
            function_call = data.get("function_call", {})
            function_name = function_call.get("name")
            arguments_str = function_call.get("arguments", "{}")
            arguments = json.loads(arguments_str)
            
            print(f"🔧 Function call: {function_name} with args: {arguments}")
            
            # Call the function
            if function_name == "create_appointment":
                result = self.create_appointment_function(arguments)
            else:
                result = {"status": "error", "message": f"Unknown function: {function_name}"}
            
            # Send function result back to OpenAI
            response = {
                "type": "conversation.item.function_call.output",
                "item_id": item_id,
                "output": json.dumps(result)
            }
            
            await self.websocket.send(json.dumps(response))
            print(f"✅ Function result sent: {result.get('status', 'unknown')}")
            
        except Exception as e:
            print(f"❌ Error handling function call: {e}")
            # Send error response
            if "item_id" in data:
                error_response = {
                    "type": "conversation.item.function_call.output",
                    "item_id": data["item_id"],
                    "output": json.dumps({"status": "error", "message": str(e)})
                }
                await self.websocket.send(json.dumps(error_response))
    
    async def send_audio(self, audio_data: bytes):
        """
        Send audio data to OpenAI Realtime API.
        
        Args:
            audio_data: PCM audio data (16-bit)
        """
        if not self.is_connected or not self.websocket:
            await self.connect_realtime_api()
        
        try:
            # Encode audio to base64
            audio_b64 = base64.b64encode(audio_data).decode('utf-8')
            
            # Send audio to OpenAI
            message = {
                "type": "input_audio_buffer.append",
                "audio": audio_b64
            }
            
            await self.websocket.send(json.dumps(message))
            
            # Commit the audio buffer
            commit_message = {
                "type": "input_audio_buffer.commit"
            }
            await self.websocket.send(json.dumps(commit_message))
            
        except Exception as e:
            print(f"❌ Error sending audio to OpenAI: {e}")
            self.is_connected = False
    
    async def get_response_audio(self) -> Optional[bytes]:
        """
        Get response audio from OpenAI.
        
        Returns:
            Audio data bytes or None
        """
        try:
            # Wait for audio with timeout
            audio = await asyncio.wait_for(self.response_audio_queue.get(), timeout=0.1)
            return audio
        except asyncio.TimeoutError:
            return None
    
    async def handle_audio_stream(self, audio_chunk: bytes) -> Optional[bytes]:
        """
        Handle incoming audio chunk and return response audio.
        
        Args:
            audio_chunk: PCM audio data from Twilio
        
        Returns:
            Response audio data or None
        """
        if not self.is_connected:
            await self.connect_realtime_api()
        
        # Send audio to OpenAI
        await self.send_audio(audio_chunk)
        
        # Get response audio
        response_audio = await self.get_response_audio()
        
        return response_audio
    
    async def close_connection(self):
        """Close OpenAI Realtime API connection."""
        if self.websocket:
            try:
                await self.websocket.close()
            except:
                pass
            self.websocket = None
        self.is_connected = False
        print("✅ Closed OpenAI Realtime API connection")
    
    def reset_conversation_state(self):
        """Reset conversation state for new call."""
        self.conversation_state = {
            "first_name": None,
            "last_name": None,
            "doctor": None,
            "date": None,
            "time": None,
            "phone": None,
            "email": None
        }

