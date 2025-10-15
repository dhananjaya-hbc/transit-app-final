# SLAIC073_Synexis

# 🚆 Smart Transit Companion: AI-Driven Multi-Modal Mobility Assistant

**Team Number:** `SLAIC073`  
**Team Name:** `Synexis`  
**Submission for:** Sri Lanka AI Challenge 2025 (SLAIC 2025)

A multilingual, AI-powered transit assistant that helps Sri Lankan commuters and tourists find bus and train schedules using natural language. Built with **LangGraph, Chroma, Gemini, FastAPI**, and **React Native Expo** mobile application, this agent supports Sinhala, Tamil, and English queries.

---

## 📋 Table of Contents
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Detailed Setup Guide](#detailed-setup-guide)
- [Running the Application](#running-the-application)
- [Features](#features)
- [Troubleshooting](#troubleshooting)
- [Project Structure](#project-structure)
- [Architecture](#architecture)

---

## 🔧 Prerequisites

Before you begin, ensure you have the following installed on your system:

### Required Software:
- **Python 3.9+** - [Download Python](https://www.python.org/downloads/)
- **Node.js 16+** and **npm** - [Download Node.js](https://nodejs.org/)
- **Git** - [Download Git](https://git-scm.com/downloads)
- **Google API Key** - [Get Gemini API Key](https://ai.google.dev/)

### For Mobile Development:
- **Expo CLI** (will be installed with dependencies)
- **iOS Simulator** (macOS only) - via Xcode
- **Android Studio** (for Android development)
- **Expo Go app** (on your mobile device for testing)

---

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/Denuwan392/SLAIC073_Synexis.git
cd SLAIC073_Synexis

# 2. Set up backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
echo "GOOGLE_API_KEY=your_api_key_here" > .env

# 3. Start backend (in one terminal)
python backend_real.py

# 4. Set up and start frontend (in another terminal)
cd ../mobile-app-expo
npm install
npm start
```

---

## 📖 Detailed Setup Guide

### Step 1: Clone the Repository

```bash
git clone https://github.com/Denuwan392/SLAIC073_Synexis.git
cd SLAIC073_Synexis
```

### Step 2: Backend Setup

#### 2.1 Navigate to Backend Directory
```bash
cd backend
```

#### 2.2 Create Virtual Environment
```bash
# On macOS/Linux:
python3 -m venv venv
source venv/bin/activate

# On Windows:
python -m venv venv
venv\Scripts\activate
```

#### 2.3 Install Python Dependencies
```bash
pip install -r requirements.txt
```

**Note:** This will install:
- FastAPI & Uvicorn (API server)
- LangGraph (AI workflow orchestration)
- ChromaDB (vector database)
- Google Generative AI (Gemini integration)
- And other dependencies

#### 2.4 Configure Environment Variables

Create a `.env` file in the `backend` directory:
```bash
# On macOS/Linux:
nano .env

# On Windows:
notepad .env
```

Add your Google API key:
```env
GOOGLE_API_KEY=your_actual_gemini_api_key_here
```

**How to get Google API Key:**
1. Go to [Google AI Studio](https://ai.google.dev/)
2. Sign in with your Google account
3. Click "Get API Key"
4. Copy the key and paste it in the `.env` file

#### 2.5 Verify Backend Installation
```bash
python backend_real.py
```

You should see:
```
Checking Chroma DB...
Current DB Count: 905
Database already populated. Skipping rebuild.
Final DB Count: 905
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Press `Ctrl+C` to stop the server for now.

---

### Step 3: Frontend Setup (Mobile App)

#### 3.1 Navigate to Mobile App Directory
```bash
cd ../mobile-app-expo
```

#### 3.2 Install Node Dependencies
```bash
npm install
```

This will install:
- Expo SDK
- React Native
- React Navigation
- Axios (for API calls)
- TypeScript support

#### 3.3 Update API Configuration

Find your computer's local IP address:

**On macOS:**
```bash
ipconfig getifaddr en0
```

**On Linux:**
```bash
hostname -I | awk '{print $1}'
```

**On Windows:**
```bash
ipconfig
# Look for IPv4 Address under your active network adapter
```

Update the API URL in `src/utils/constants.ts`:
```typescript
export const API_BASE_URL = 'http://YOUR_IP_ADDRESS:8000';
```

Example: `export const API_BASE_URL = 'http://10.10.27.7:8000';`

**Important:** 
- Use your actual local IP address (not `localhost` or `127.0.0.1`)
- This allows your mobile device to connect to the backend on your computer
- Both devices must be on the same WiFi network

---

## 🎯 Running the Application

You'll need **TWO terminal windows** to run both backend and frontend simultaneously.

### Terminal 1: Start Backend Server

```bash
# Navigate to backend directory
cd backend

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Start the server
python backend_real.py
```

**Expected Output:**
```
Checking Chroma DB...
Current DB Count: 905
Database already populated. Skipping rebuild.
Final DB Count: 905
INFO:     Started server process [XXXXX]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

✅ Backend is now running on `http://0.0.0.0:8000`

---

### Terminal 2: Start Frontend (Expo App)

```bash
# Navigate to mobile app directory
cd mobile-app-expo

# Start Expo development server
npm start
```

**Expected Output:**
```
Starting Metro Bundler
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
█ ▄▄▄▄▄ █   █▄▀▀▄██ ▄▄▄▄▄ █
█ █   █ █ ▀▄ █▀██▄█ █   █ █
...

› Metro waiting on exp://YOUR_IP:8081
› Web is waiting on http://localhost:8081

› Press w │ open web
› Press a │ open Android
› Press i │ open iOS simulator
```

✅ Frontend is now running!

---

### Opening the App

You have **4 options** to view the app:

#### Option 1: Web Browser (Easiest for Testing)
Press `w` in the terminal or open: `http://localhost:8081`

#### Option 2: iOS Simulator (macOS only)
Press `i` in the terminal
- Requires Xcode installed
- iOS Simulator will open automatically

#### Option 3: Android Emulator
Press `a` in the terminal
- Requires Android Studio installed
- Android Emulator must be running

#### Option 4: Physical Device (Best for Real Testing)
1. Install **Expo Go** app from:
   - [iOS App Store](https://apps.apple.com/app/expo-go/id982107779)
   - [Google Play Store](https://play.google.com/store/apps/details?id=host.exp.exponent)
2. Scan the QR code shown in the terminal
3. The app will load on your device

**Note:** Your phone and computer must be on the same WiFi network!

---

## ✨ Features

### 1. Multilingual Support
- **Sinhala:** "කොළඹ සිට කැන්ඩිය බස් මොනවද?"
- **Tamil:** "கொழும்புவிலிருந்து காலி செல்ல ரயில் உள்ளதா?"
- **English:** "Show me trains from Colombo to Badulla"

### 2. Natural Language Queries
Ask questions naturally:
- "Bus from Colombo to Kandy after 6 PM"
- "Luxury buses only"
- "Train schedule for tomorrow"
- "How to get to Galle?"

### 3. Multi-Modal Transport
- 🚌 **Bus Schedules** - Luxury and normal buses
- 🚂 **Train Schedules** - All major routes
- 🗺️ **Route Planning** - Multi-leg journeys

### 4. Smart Features
- Auto-detects language
- Filters by time and service type
- Tourist-friendly responses with landmarks
- Real-time train tracking (if API available)
- Lists available timetables

### 5. Conversational Interface
- Greet the assistant: "Hello", "Hi", "ආයුබෝවන්"
- Ask for help: "What can you do?"
- List timetables: "What schedules do you have?"

---

## 🐛 Troubleshooting

### Backend Issues

#### Issue: "GOOGLE_API_KEY not found"
**Solution:**
```bash
# Ensure .env file exists in backend directory
cd backend
cat .env  # Should show: GOOGLE_API_KEY=...

# If not, create it:
echo "GOOGLE_API_KEY=your_key_here" > .env
```

#### Issue: Port 8000 already in use
**Solution:**
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9

# Or run on a different port
python backend_real.py --port 8001
```

#### Issue: Module not found errors
**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

---

### Frontend Issues

#### Issue: "Network Error" when sending messages
**Solution:**
1. Check if backend is running (`http://YOUR_IP:8000`)
2. Verify IP address in `src/utils/constants.ts` matches your computer's IP
3. Ensure both devices are on the same WiFi network
4. Test backend directly: `curl http://YOUR_IP:8000/ask -X POST -H "Content-Type: application/json" -d '{"query":"test"}'`

#### Issue: Expo not starting
**Solution:**
```bash
# Clear cache and restart
npm start -- --clear

# Or reinstall dependencies
rm -rf node_modules
npm install
```

#### Issue: Can't scan QR code
**Solution:**
- Make sure your phone has the **Expo Go** app installed
- Check that phone and computer are on the same WiFi
- Use web version instead (press `w`)

---

### Common Errors

#### ChromaDB Issues
```bash
# If you see ChromaDB errors, delete and rebuild:
cd backend
rm -rf chroma_db
python backend_real.py  # Will rebuild automatically
```

#### TypeScript Errors
```bash
# In mobile-app-expo directory:
npm run tsc  # Check for type errors
```

---

## 📁 Project Structure

```
SLAIC073_Synexis/
├── backend/
│   ├── backend_real.py          # Main FastAPI application
│   ├── backend.py               # Alternative backend version
│   ├── documents.py             # Transport timetable data
│   ├── data_pipeline.py         # Data processing utilities
│   ├── requirements.txt         # Python dependencies
│   ├── .env                     # Environment variables (create this)
│   ├── Dockerfile               # Docker configuration
│   ├── Procfile                 # Deployment configuration
│   ├── runtime.txt              # Python version specification
│   ├── vercel.json              # Vercel deployment config
│   ├── chroma_db/               # Vector database storage
│   │   ├── chroma.sqlite3       # ChromaDB database file
│   │   └── [embeddings]         # Vector embeddings
│   ├── static/                  # Static web interface
│   │   └── index.html           # Chat interface
│   └── api/
│       └── index.py             # API route handlers
│
├── mobile-app-expo/
│   ├── App.tsx                  # Main app component
│   ├── index.ts                 # App entry point
│   ├── package.json             # Node dependencies
│   ├── tsconfig.json            # TypeScript configuration
│   ├── app.json                 # Expo configuration
│   ├── eas.json                 # Expo build configuration
│   ├── vercel.json              # Vercel deployment config
│   ├── src/
│   │   ├── components/          # Reusable UI components
│   │   │   ├── ChatBubble.tsx   # Message bubble component
│   │   │   ├── Header.tsx       # App header
│   │   │   └── InputField.tsx   # Message input field
│   │   ├── screens/             # App screens
│   │   │   ├── ChatScreen.tsx   # Main chat interface
│   │   │   ├── HomeScreen.tsx   # Home/welcome screen
│   │   │   └── SettingsScreen.tsx # Settings page
│   │   ├── navigation/          # Navigation setup
│   │   │   └── AppNavigator.tsx # Navigation structure
│   │   ├── services/            # External services
│   │   │   ├── api.ts           # Backend API calls
│   │   │   └── storage.ts       # Local storage utilities
│   │   ├── types/               # TypeScript type definitions
│   │   │   └── index.ts         # Type definitions
│   │   └── utils/               # Helper functions
│   │       ├── constants.ts     # App constants & config
│   │       └── helpers.ts       # Utility functions
│   └── assets/                  # Images, fonts, icons
│       ├── icon.png
│       ├── splash-icon.png
│       ├── adaptive-icon.png
│       └── favicon.png
│
└── README.md                    # This file
```

---

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface Layer                     │
├─────────────────────────────────────────────────────────────┤
│  Mobile App (React Native Expo)  │  Web Interface (HTML/JS) │
│  • ChatScreen                     │  • Simple chat UI        │
│  • Message history                │  • Real-time responses   │
│  • Multilingual input             │                          │
└────────────────┬────────────────────────────────────────────┘
                 │ HTTP/REST API
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                      Backend Layer                           │
├─────────────────────────────────────────────────────────────┤
│  FastAPI Server (Python)                                     │
│  • POST /ask - Main chat endpoint                           │
│  • CORS enabled for mobile/web                              │
│  • Request validation with Pydantic                          │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                    AI Orchestration Layer                    │
├─────────────────────────────────────────────────────────────┤
│  LangGraph State Machine                                     │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 1. Translate Query → Detect language (si/ta/en)     │   │
│  │ 2. Handle Small Talk → Greetings/thanks             │   │
│  │ 3. List Timetables → Show available schedules       │   │
│  │ 4. Fetch Real-time → Train tracking API             │   │
│  │ 5. Extract Legs → Parse travel route                │   │
│  │ 6. Retrieve Passages → ChromaDB vector search       │   │
│  │ 7. Generate Answer → LLM reasoning                  │   │
│  │ 8. Check Real-time → Add live updates               │   │
│  │ 9. Translate Back → Return in user's language       │   │
│  └─────────────────────────────────────────────────────┘   │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                      Data & AI Layer                         │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────────┐  ┌──────────────────────────────┐    │
│  │  ChromaDB        │  │  Google Gemini AI            │    │
│  │  Vector Store    │  │  • Embeddings (text-004)     │    │
│  │                  │  │  • LLM (gemini-1.5-flash)    │    │
│  │  905 documents   │  │  • Language detection        │    │
│  │  with metadata   │  │  • Answer generation         │    │
│  │  (origin, dest)  │  │  • Translation               │    │
│  └──────────────────┘  └──────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **User Input** → Mobile app or web interface
2. **API Request** → POST to `/ask` endpoint with query
3. **Language Detection** → Gemini identifies Sinhala/Tamil/English
4. **Query Processing** → LangGraph orchestrates workflow:
   - Checks for greetings/small talk
   - Checks for timetable list requests
   - Extracts travel legs (origin → destination)
5. **Vector Search** → ChromaDB retrieves relevant timetable passages
6. **LLM Generation** → Gemini generates natural language response
7. **Translation** → Converts answer back to user's language if needed
8. **Response** → Returns JSON with final answer to frontend

### Technologies Used

- **Backend Framework:** FastAPI (Python)
- **AI Orchestration:** LangGraph
- **Vector Database:** ChromaDB with HNSW indexing
- **LLM & Embeddings:** Google Gemini (gemini-1.5-flash, text-embedding-004)
- **Frontend:** React Native (Expo), TypeScript
- **Navigation:** React Navigation
- **HTTP Client:** Axios
- **Deployment:** Vercel-ready configuration

---

## 🎨 Usage Examples

### Example 1: Simple Bus Query (English)
```
User: "Show me buses from Colombo to Kandy"

Response:
🚌 Yes! Here are buses from Colombo to Kandy:

Luxury Buses:
• EX001 — Departs 5:00, Arrives 7:15
• EX002 — Departs 6:30, Arrives 8:45

Normal Buses:
• NB-1234 — Departs 5:30, Arrives 8:00
• NB-5678 — Departs 6:00, Arrives 8:30

... and 15 more. Say 'after 6 PM' or 'luxury only' to filter.
```

### Example 2: Train Query (Sinhala)
```
User: "කොළඹ සිට බදුල්ල දුම්රිය"

Response:
🚂 ඔව්! කොළඹ සිට බදුල්ල දුම්රිය:

T009 (රාත්‍රී තැපෑල) - පිටත්වීම 21:30, පැමිණීම 07:15 (+1 දින)
නැවතුම්: කැන්ඩි, නානු ඔය, හපුතලේ
```

### Example 3: Multi-leg Journey (Tamil)
```
User: "கொழும்புவிலிருந்து காலிக்கு, பிறகு மாத்தறைக்கு"

Response:
📍 உங்கள் பயணம்:

Leg 1: கொழும்பு → காலி
🚂 T006 (சமுத்ரா தேவி) - புறப்பாடு 7:15, வருகை 9:30

Leg 2: காலி → மாத்தறை
🚌 பேருந்து NB-4321 - புறப்பாடு 10:00, வருகை 11:15
```

### Example 4: Filter by Time
```
User: "Luxury buses from Colombo to Matale after 6 PM"

Response:
🌙 Evening Luxury Buses (Colombo → Matale):

• LX-789 — Departs 18:30, Arrives 20:45 (AC, Reclining seats)
• LX-790 — Departs 19:00, Arrives 21:15 (AC, WiFi)
• LX-791 — Departs 20:30, Arrives 22:45 (AC, Reclining seats)
```

---

## 🔒 Security Notes

- **API Keys:** Never commit `.env` files to version control
- **CORS:** Currently set to `allow_origins=["*"]` for development. In production, specify exact origins
- **Rate Limiting:** Consider adding rate limiting for production deployment
- **Input Validation:** All inputs are validated through Pydantic models

---

## 🚢 Deployment

### Backend Deployment (Vercel)
```bash
cd backend
vercel deploy
```

### Frontend Deployment (Expo)
```bash
cd mobile-app-expo
eas build --platform all
eas submit --platform all
```

---

## 🧪 Testing

### Backend API Testing
```bash
# Test health check
curl http://localhost:8000

# Test chat endpoint
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "Colombo to Kandy buses"}'
```

### Frontend Testing
```bash
cd mobile-app-expo
npm test
```

---

## 📝 Development Notes

### Adding New Routes
1. Add timetable data to `backend/documents.py`
2. Rebuild ChromaDB by deleting `chroma_db/` folder
3. Restart backend to rebuild database

### Customizing UI
- Colors: Edit `mobile-app-expo/src/utils/constants.ts`
- Components: Modify files in `src/components/`
- Screens: Update files in `src/screens/`

### API Configuration
- Backend port: Change in `backend_real.py` (line 812)
- Frontend API URL: Update in `src/utils/constants.ts`

---

## 🤝 Contributing

This project was built for SLAIC 2025. For questions or improvements:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

---

## 📄 License

This project is submitted for the Sri Lanka AI Challenge 2025 (SLAIC 2025).

---

## 👥 Team Information

**Team Number:** SLAIC073  
**Team Name:** Synexis  
**Contact:** ddenuwan38@gmail.com  
**Repository:** [GitHub - SLAIC073_Synexis](https://github.com/Denuwan392/SLAIC073_Synexis)

---

## 🏆 Built With

- **LangGraph** – Multi-agent AI workflow orchestration
- **ChromaDB** – Vector database for semantic search
- **Google Gemini** – LLM & embeddings (gemini-1.5-flash, text-embedding-004)
- **FastAPI** – High-performance Python API framework
- **React Native (Expo)** – Cross-platform mobile development
- **TypeScript** – Type-safe frontend development
- **Uvicorn** – ASGI server for FastAPI

---

## 🎯 Project Goals

This project addresses the **Smart Transit Companion** case study by:
- ✅ Making public transport schedules accessible to everyone
- ✅ Supporting multiple languages (Sinhala, Tamil, English)
- ✅ Providing real-time information where available
- ✅ Offering a natural, conversational interface
- ✅ Being mobile-first and tourist-friendly

---

## 📞 Support

For issues or questions:
- 📧 Email: ddenuwan38@gmail.com
- 🐛 Issues: [GitHub Issues](https://github.com/Denuwan392/SLAIC073_Synexis/issues)

---

## 🙏 Acknowledgments

- Sri Lanka AI Challenge 2025 organizers
- Google AI for Gemini API access
- Sri Lanka Railways for inspiration
- Open-source community for tools and libraries

---

**Made with ❤️ for SLAIC 2025 by Team Synexis**