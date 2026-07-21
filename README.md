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

---

## Development Journey & Notes

### Process & Workflow
Good.
I will briefly write about the process and choices.
- I chose fastAPI as a backend server because it has built-in async capabilities, and it also supports built-in validation along with Pydantic.
- In the route of taking all the architectures from Mongo, I did it with pagination, so that there would be no load on the site assuming there would be thousands of architectures.
- In the search part - at first I did a relatively naive search (I didn't know the field at all) of entering a URL, and a tool that searches within the site to a certain depth for several pages,
downloading the HTML,
filtering, by downloading all the unimportant parts of the HTML,
then there was a semantic search of words - such as "architecture" AWS, S3 and other things related to AWS, and only if a positive result was found -
I would send to LLM to process the result and give a value.

This changed to using Google's google-search, a tool that allows searching all sites without getting involved with a filter, and without entering a URL when you want to search again.

- The search takes some time, so it is done in task_background so as not to leave the connection to the API open

- Retry was used.

- When introducing a new architecture, in order to avoid duplicate architectures,
it searches for a different style each time with prompts that change with each search.
And to still prevent duplication in the DB, I converted the data itself in Json format to a Hash function so that if they had exactly the same data - they would not enter Mongo.

- In route recommendations, I did something like this - the customer entered his request, and I retrieved from Mongo the architecture closest to his request and this was done according to a score.
A match was needed in the use case, and if there was a match in the rest of the data - each piece of data gave a certain score. (According to a choice I saw fit, to divide a point, to divide a point and a half, etc.)
After the match was found - the architecture was sent to Gemini so that it could match an architecture to the customer according to the architecture sent. (A kind of RAG, only without vector search)

- In the frontend I used react.
- On the home page you see some of the architectures, as soon as you scroll down more architectures are added, not everything is retrieved at once. (pagination as we said)
- There is a button to scrape more architectures. At the end of the process More are being added.
- And there is a get recommendations button, where the customer enters their data, and receives a recommendation based on an existing architecture in the system.
The result (result = the services and the connections between them) is seen in the UI, and can also be seen as JSON for the purpose of pasting elsewhere, or generooting an image by another LLM, etc..

- Of course, I added docker and docker compose along with instructions for operation in the README.

I tried to maintain a modular and clear structure in the project.

- Things that I would improve/add when there was a matter of scale and assuming it was a real production.

- When a scan is activated - if the server goes down, the scan also goes down, the solution is of course something like celery/SQS, i.e. separate it to a separate, independent server.

- The whole Observability thing

I think that's mainly it.
