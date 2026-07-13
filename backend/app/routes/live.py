from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
import asyncio
import database
import models
import schemas
import auth
from serial_reader import telemetry_queue

router = APIRouter(prefix="/api/live", tags=["Live Telemetry"])

@router.get("", response_model=schemas.TelemetryResponse)
def get_most_recent_telemetry(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Fetch the absolute latest parsed CSI telemetry record."""
    telemetry = (
        db.query(models.Telemetry)
        .order_by(models.Telemetry.timestamp.desc())
        .first()
    )
    return telemetry

@router.websocket("/ws")
async def websocket_telemetry_endpoint(websocket: WebSocket):
    """WebSocket connection that streams real-time telemetry updates to the dashboard."""
    await websocket.accept()
    
    try:
        while True:
            # Check the thread-safe telemetry queue for updates
            try:
                # Get item from queue without blocking the async event loop
                # Run executor for non-blocking queue read, or a quick loop check
                # since we don't want to block the loop, we do get_nowait in a try block.
                # if empty, wait 100ms and check again.
                while not telemetry_queue.empty():
                    data = telemetry_queue.get_nowait()
                    await websocket.send_json(data)
                    telemetry_queue.task_done()
            except Exception:
                pass
            
            # Idle wait to yield CPU and control flow to other connections
            await asyncio.sleep(0.1)
            
    except WebSocketDisconnect:
        # Client disconnected
        pass
