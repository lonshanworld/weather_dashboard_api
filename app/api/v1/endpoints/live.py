"""
WebSocket endpoint for live telemetry streaming.
Provides real-time updates to connected clients.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import logging

from app.services.broadcast_service import connection_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/live", tags=["websocket"])


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time telemetry streaming.
    
    Clients connect to this endpoint to receive live updates when new
    sensor data is ingested via the /sensor/ingest endpoint.
    
    Connection lifecycle:
    1. Client connects
    2. Server sends welcome message
    3. Server broadcasts all new readings to connected clients
    4. Client disconnects (manually or on error)
    """
    await connection_manager.connect(websocket)
    
    try:
        # Send welcome message
        await connection_manager.send_personal_message(
            {
                "event_type": "connection_established",
                "message": "Connected to Weather Dashboard live stream",
                "active_connections": connection_manager.get_connection_count()
            },
            websocket
        )
        
        # Keep connection alive and handle incoming messages
        while True:
            # Wait for any client messages (heartbeat, ping, etc.)
            data = await websocket.receive_text()
            
            # Echo back for heartbeat/ping purposes
            if data == "ping":
                await connection_manager.send_personal_message(
                    {"event_type": "pong", "message": "pong"},
                    websocket
                )
            
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)
        logger.info("WebSocket client disconnected normally")
        
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        connection_manager.disconnect(websocket)
