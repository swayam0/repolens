# RepoLens 🔍

RepoLens is an AI-powered code analysis tool that ingests public GitHub repositories and indexes their codebase in memory. It enables users to ask natural language questions about the codebase and returns detailed answers with exact file and line citations.

![demo](demo.png)

## Tech Stack & Badges

- **Backend**: ![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=flat&logo=fastapi) ![LangChain](https://img.shields.io/badge/LangChain-1C3C3A?style=flat) ![FAISS](https://img.shields.io/badge/FAISS-007ACC?style=flat) ![Google Gemini](https://img.shields.io/badge/Gemini-8E75C2?style=flat&logo=googlegemini)
- **Frontend**: ![React](https://img.shields.io/badge/React-20232A?style=flat&logo=react) ![Vite](https://img.shields.io/badge/Vite-646CFF?style=flat&logo=vite)

---

## Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/swayam0/repolens.git
cd repolens
```

### 2. Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Install the Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure your API key. Create a `.env` file by copying the template:
   ```bash
   cp .env.example .env
   ```
   Open the `.env` file and replace `your_gemini_api_key_here` with your actual Google Gemini API key:
   ```env
   GEMINI_API_KEY=your_actual_api_key
   ```
4. Run the FastAPI development server:
   ```bash
   uvicorn main:app --reload
   ```
   The backend will be running at `http://localhost:8000`.

### 3. Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd ../frontend
   ```
2. Install the node modules:
   ```bash
   npm install
   ```
3. Run the Vite development server:
   ```bash
   npm run dev
   ```
   The frontend will be running at `http://localhost:5173`.

---

## Usage

1. Paste a public GitHub repository URL (e.g. `https://github.com/pallets/click`) into the input field.
2. Click **[ INGEST REPO ]** and wait for the code chunking and indexing to complete.
3. Start asking natural language questions in the terminal window. Under each answer, see the **SOURCES** section showing cited code snippets and their respective line ranges.

---

Built with ❤️ by **Swayam Awari — AI Integration Engineer**
- GitHub: [github.com/swayam0](https://github.com/swayam0)
