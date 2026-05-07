# Luxury E-Commerce ChatBot (ShopNex)

A **full-stack luxury e-commerce demo** with an AI-powered chatbot, seller dashboard, live support ticketing, and a modern React + FastAPI architecture.

The backend is built with **FastAPI + MongoDB**, and the frontend is a **React + Vite** SPA. An integrated **AI assistant** uses **Groq LLM + ChromaDB vector store** for retrieval-augmented responses.

---

## Key Features

- **AI Chatbot (RAG)**: Groq LLM + ChromaDB embedding search provides product-aware responses for customer queries.
- **Multi-role support**: Customer, Seller, and Admin experiences.
- **Shop functionality**: Product browsing, cart, checkout, order history, and seller product management.
- **Live chat + support tickets**: Create and track support tickets, send messages in real-time.
- **Seeded data**: Starts with pre-created sellers, products, and a demo customer for fast evaluation.
- **File uploads**: Product images and avatars uploaded to `/uploads` and served statically.

---

## Tech Stack

- Backend: `FastAPI`, `uvicorn`, `MongoDB (motor)`, `Pydantic`, `passlib`, `python-jose`
- Frontend: `React`, `Vite`, `React Router`, `Axios`
- AI: `Groq` LLM, `ChromaDB` vector store, `SentenceTransformers` embeddings

---

## Prerequisites

- Python 3.10+ (recommended)
- Node.js 18+ (or latest LTS)
- MongoDB (local or Atlas)
- (Optional but recommended) Groq API key to enable full chatbot behavior

---

## Quick Start (Local)

### 1) Backend (FastAPI)

1. Open a terminal and navigate to:
   ```bash
   cd backend
   ```

2. Create and activate a Python virtual environment:
   ```bash
   python -m venv .venv
   # Windows
   .\.venv\Scripts\activate
   # macOS/Linux
   # source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in `backend/` (see **Environment Variables** below). Example:

   ```env
   MONGODB_URI=mongodb://localhost:27017
   DATABASE_NAME=shopnex
   JWT_SECRET=your-strong-secret
   GROQ_API_KEY=your-groq-api-key
   ELEVENLABS_API_KEY=your-elevenlabs-api-key
   ```

5. Run the backend:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

The server will seed sample users, products, and seller data automatically when the database is empty.

### 2) Frontend (React + Vite)

1. Open a new terminal and navigate to:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run the dev server:
   ```bash
   npm run dev
   ```

The frontend runs by default at `http://localhost:5173` and expects the backend at `http://localhost:8000`.

---

## Environment Variables (Backend)

Create a `.env` in `backend/` with values like:

```env
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=shopnex
JWT_SECRET=shopnex-super-secret-key-change-in-production-2024
HOST=0.0.0.0
PORT=8000
UPLOAD_DIR=uploads

# AI (optional, but required for full chatbot experience)
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=llama-3.1-8b-instant
CHROMADB_PATH=./chromadb_data

# Optional text-to-speech
ELEVENLABS_API_KEY=your-elevenlabs-api-key
```

> If `GROQ_API_KEY` is missing or invalid, the chatbot runs in a limited mode without LLM responses.

---

## AI Chatbot Details

- Uses **Groq LLM** for intent classification, sentiment analysis, and response generation.
- Uses **ChromaDB** with **SentenceTransformer embeddings** to search product catalog and knowledge base.
- Products and knowledge entries are automatically seeded on startup (first run).
- Chat history is stored in MongoDB and can be retrieved by the user.

---

## Seeded Accounts (Demo)

The app seeds the following accounts on the first run:

- **Admin**: created automatically (no fixed credentials; run backend and inspect logs for the admin user created)
- **Demo Customer**:
  - Email: `john@example.com`
  - Password: `customer123`

There are also pre-seeded seller accounts as defined in `backend/data/sellers.py`.

---

## API Overview

The backend exposes a REST API under `/api`. Key endpoints include:

- `POST /api/auth/register` — create account
- `POST /api/auth/login` — login and get JWT
- `GET /api/auth/me` — get current user profile
- `GET /api/products` — list products
- `POST /api/cart` — manage cart
- `POST /api/orders` — place order
- `POST /api/chat` — send prompt to AI chatbot
- `POST /api/chat/feedback` — submit feedback
- `POST /api/chat/ticket` — create support ticket
- `POST /api/live-chat/{ticket_id}/message` — send live chat message

> See `backend/routes/` for full route definitions.

---

## Testing

The backend includes a basic test file: `backend/test_chatbot.py`. Run it with:

```bash
cd backend
python -m pytest test_chatbot.py
```

---

## Notes / Troubleshooting

- **MongoDB connection issues**: Ensure MongoDB is running and `MONGODB_URI` is correct.
- **Uploads directory**: `backend/uploads/` is created automatically.
- **Frontend CORS**: Backend allows CORS from `localhost:5173`, `localhost:3000`, and `127.0.0.1:5173`.
- **Chatbot missing responses**: If `GROQ_API_KEY` is not set, chatbot will run in limited mode.

---

## Project Structure

```
backend/       # FastAPI server and AI services
frontend/      # React / Vite UI
```

---

## Next Improvements (Suggestions)

- Add a production-ready deployment guide (Docker, Kubernetes, Vercel/Netlify)
- Improve authentication with refresh tokens
- Add Stripe/PayPal payment integration
- Add chat rating / transcript export

---

## License

This project is provided as-is for demo and learning purposes.
