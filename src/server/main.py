import os
import sys
import uvicorn
from dotenv import load_dotenv

# Ensure server directory is in sys.path
server_dir = os.path.dirname(os.path.abspath(__file__))
if server_dir not in sys.path:
    sys.path.insert(0, server_dir)
    
# Load configuration environment variables from .env
load_dotenv()

port = int(os.getenv("PORT", 8000))
host = os.getenv("HOST", "0.0.0.0")

if __name__ == "__main__":
    # Start the FastAPI server using Uvicorn
    # Loads the app from the api.route module
    
    print(f"Starting ArchScout API Server on http://{host}:{port}...")
    uvicorn.run("api.route:app", host=host, port=port, reload=True)

