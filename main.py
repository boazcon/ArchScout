import os
import sys
import uvicorn
from dotenv import load_dotenv

# Load configuration environment variables from .env
load_dotenv()

if __name__ == "__main__":
    # Start the FastAPI server using Uvicorn
    # Loads the app from the src.server.app module
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "127.0.0.1")
    
    print(f"Starting ArchScout API Server on http://{host}:{port}...")
    uvicorn.run("src.server.app:app", host=host, port=port, reload=True)
