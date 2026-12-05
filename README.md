# Medi-Help
An educational symptom information chatbot built with React and FastAPI. It can ask follow-up questions and provide general information with source links.
**Medi-Help does not diagnose or provide medical advice.** AI responses may be inaccurate. Seek medical help promptly for severe or rapidly worsening symptoms. Don’t enter identifying details; messages and recent chat history are sent to OpenRouter.
## Requirements
- Node.js and npm- Python 3.11 or newer- An OpenRouter API key (free model use may be rate-limited)
Install Python from the [official downloads page](https://www.python.org/downloads/). Choose the Windows or macOS installer; on Linux, use your distribution’s package manager. Check installation with `py --version` on Windows or `python3 --version` on macOS/Linux.
## Setup
Clone the repository and install frontend packages:
```bashgit clone https://github.com/peltiers-svg/Medical-Chatbot.gitcd Medical-Chatbotnpm install```
### Start the backend
In a terminal, go to `backend` and create a virtual environment:
```bashcd backendpy -m venv .venv```
On Windows PowerShell, activate it with:
```powershell.\.venv\Scripts\Activate.ps1```
On macOS/Linux, create and activate it with:
```bashpython3 -m venv .venvsource .venv/bin/activate```
Install dependencies:
```bashpip install -r requirements.txt```
Create `backend/.env` and add your key:
```textOPENROUTER_API_KEY=your_key_here```
Keep the key private; don’t commit the `.env` file. Start the backend from the `backend` folder:
```bashuvicorn main:app --reload```
### Start the frontend
In a second terminal, from the repository folder, run:
```bashnpm run dev```
Open the Vite address shown in the terminal, usually `http://localhost:5173`. Keep both terminals running.
## Use
Enter symptoms and select **Send**. Answer follow-up questions if asked. Use **Clear chat** to erase the conversation from the page and this browser.
- Backend health check: `http://127.0.0.1:8000/api/health`- API documentation: `http://127.0.0.1:8000/docs`
## Main files
- `src/App.jsx` — chat interface, message handling, and browser storage.- `backend/main.py` — API, input checks, emergency phrase check, and OpenRouter requests.- `backend/requirements.txt` — backend dependencies.
