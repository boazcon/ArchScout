# ArchScout 

ArchScout is an automated cloud architecture discovery, recommendation, and adaptation platform. It leverages MongoDB vector/aggregation searches and Gemini LLM models to recommend and tailor cloud architecture topologies to specific client workload requirements.

---

## Architecture Overview

The system consists of three main components orchestrated with Docker Compose:

1. **Frontend**: React + Vite Single Page Application served via Nginx on port `3000`.
2. **Backend API**: Python FastAPI application running on Uvicorn on port `8000`.
3. **Database**: MongoDB 6.0 data store on port `27017` with Mongo-Express admin dashboard on port `8081`.

```
ArchScout/
├── docker-compose.yml
├── README.md
└── src/
    ├── frontend/                # React + Vite UI
    │   ├── Dockerfile
    │   ├── nginx.conf
    │   └── src/
    └── server/                  # FastAPI Backend API
        ├── Dockerfile
        ├── main.py
        ├── requirements.txt
        ├── api/                 # API Routes & Helper Functions
        ├── db/                  # Database Connections & Storage Logic
        └── models/              # Pydantic Schemas
```

---

## Quick Start with Docker Compose

Ensure Docker and Docker Compose are installed on your machine.

### 1. Clone & Setup Environment Variables
Create a `.env` file in the root directory (or in `src/server/.env`):

```env
GEMINI_API_KEY=your_gemini_api_key_here
MONGO_URI=mongodb://mongodb:27017
HOST=0.0.0.0
PORT=8000
```

### 2. Build and Launch Services

To build and start all containers in the background:

```bash
docker-compose up --build -d
```

To view live service logs:

```bash
docker-compose logs -f
```

---

## Access Points

| Service | URL | Description |
| :--- | :--- | :--- |
| **Frontend Web App** | [http://localhost:3000](http://localhost:3000) | Main User Interface |
| **Backend API Docs** | [http://localhost:8000/docs](http://localhost:8000/docs) | Swagger UI Interactive API Docs |
| **Mongo Express UI** | [http://localhost:8081](http://localhost:8081) | MongoDB Web Admin (`admin`/`pass`) |

---

## Local Development (Without Docker)

### Backend Setup
```bash
cd src/server
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Frontend Setup
```bash
cd src/frontend
npm install
npm run dev
```

---

## Stopping Services

To stop and remove all running containers:

```bash
docker-compose down
```

To stop services and remove volumes (clears database):

```bash
docker-compose down -v
```
