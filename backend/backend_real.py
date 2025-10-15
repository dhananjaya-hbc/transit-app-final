import os
import re
import json
from typing import TypedDict, List, Optional
from dotenv import load_dotenv
import random

# LangGraph & LangChain
from langgraph.graph import StateGraph, END


# Google GenAI
import google.generativeai as genai
from google.api_core import retry
from google.generativeai import types as genai_types

# Chroma
import chromadb
from chromadb import Documents, EmbeddingFunction, Embeddings


TRAIN_ROUTE_MAPPING = {
    "Colombo to Kandy": ["T001", "T002", "T008"],  # Udarata Menike, Podi Menike, Rajadhani
    "Colombo to Badulla": ["T009"],               # Night Mail
    "Colombo to Jaffna": ["T010"],                # Express Train
    "Colombo to Galle": ["T006"],                 # Samudra Devi
    "Colombo to Anuradhapura": ["T004"],          # Yal Devi
    "Colombo to Matale": ["T005"],                # Deyata Kirula
    "Colombo to Trincomalee": ["T007"],           # Uttara Devi
    "Colombo to Matara": ["T003"],                # Ruhunu Kumari
}


TIMETABLE_TITLES = [
    "🚌 Ambalangoda ↔ Colombo Bus Schedule",
    "🚍 Colombo ↔ Matale Bus Schedule (Luxury & Normal)",
    "🚋 Kandy ↔ Kurunegala Bus Schedule (with intermediate stops)",
    "🚐 Colombo ↔ Negombo Bus Schedule (Normal & Alternate Routes)",
]


def or_reducer(left: bool, right: bool) -> bool:
    """Reducer that returns True if any value is True."""
    return left or right

# Load environment
load_dotenv()
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("⚠️ GOOGLE_API_KEY not found in .env")

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Create a GenerativeModel instance for text generation
# Using gemini-2.0-flash-exp (GPT-5 mini equivalent) for all clients
model = genai.GenerativeModel('gemini-2.0-flash-exp')

from typing import Annotated
import operator

# ===========================
# END OF DOCUMENTS 
# ===========================
from documents import DOCUMENT1, DOCUMENT2, DOCUMENT3, DOCUMENT4, DOCUMENT5, DOCUMENT0, DOCUMENT6, DOCUMENT7, DOCUMENT8, DOCUMENT9, DOCUMENT10, DOCUMENT11, DOCUMENT12, DOCUMENT13, DOCUMENT14, DOCUMENT15, DOCUMENT16
documents = [DOCUMENT1, DOCUMENT2, DOCUMENT3, DOCUMENT4, DOCUMENT5, DOCUMENT0, DOCUMENT6, DOCUMENT7, DOCUMENT8, DOCUMENT9, DOCUMENT10, DOCUMENT11, DOCUMENT12, DOCUMENT13, DOCUMENT14, DOCUMENT15, DOCUMENT16 ]

# ===========================
#  Gemini Embedding Function for Chroma
# ===========================
class GeminiEmbeddingFunction(EmbeddingFunction):
    document_mode = True
    
    def __init__(self):
        # Add initialization to suppress the deprecation warning
        super().__init__()

    def __call__(self, input: Documents) -> Embeddings:
        # Split input into batches of 50 (reduced from 100)
        batch_size = 50
        all_embeddings = []

        for i in range(0, len(input), batch_size):
            batch = input[i:i + batch_size]
            task = "retrieval_document" if self.document_mode else "retrieval_query"
            try:
                response = genai.embed_content(
                    model='models/text-embedding-004',
                    content=batch,
                    task_type=task
                )
                
                # Handle API response format (dictionary with 'embedding' key containing list of lists)
                if isinstance(response, dict) and 'embedding' in response:
                    embeddings = response['embedding']  # This is a list of lists
                    all_embeddings.extend(embeddings)
                else:
                    raise ValueError(f"Unexpected response format: {type(response)}")
                    
            except Exception as e:
                print(f"Error embedding batch {i} to {i + len(batch)}: {e}")
                # Add zeros for failed batch (not ideal, but keeps count)
                for _ in batch:
                    all_embeddings.append([0.0] * 768)
                # Add a small delay before retrying
                import time
                time.sleep(1)

        return all_embeddings

# ===========================
# Initialize Chroma
# ===========================
embed_fn = GeminiEmbeddingFunction()
chroma_client = chromadb.PersistentClient(path="./chroma_db")
DB_NAME = "googlecardb"
db = chroma_client.get_or_create_collection(name=DB_NAME, embedding_function=embed_fn)


def parse_route_document(doc_text: str) -> list:
    """Parse raw document into structured chunks with metadata."""
    chunks = []
    lines = doc_text.strip().split("\n")
    for line in lines:
        line = line.strip()
        if not line or "Route:" not in line:
            continue

        # Extract route: "Route: Origin to Destination"
        if "Route:" in line:
            try:
                route_part = line.split("Route:")[1].split(".")[0].strip()
                if " to " in route_part:
                    origin, destination = route_part.split(" to ", 1)
                    origin = origin.strip()
                    destination = destination.strip()

                    # Create structured chunk
                    chunk_text = line  # Use full line as passage
                    metadata = {
                        "origin": origin,
                        "destination": destination,
                        "route": f"{origin} to {destination}"
                    }
                    chunks.append({
                        "text": chunk_text,
                        "metadata": metadata
                    })
            except Exception as e:
                print(f"Failed to parse line: {line}, error: {e}")
    return chunks


print("Checking Chroma DB...")

# Only rebuild if database is empty or corrupted
try:
    current_count = db.count()
    print(f"Current DB Count: {current_count}")
    
    if current_count == 0:
        print("Database is empty. Rebuilding with metadata...")
        
        # Parse all documents
        all_chunks = []
        for doc in documents:
            chunks = parse_route_document(doc)
            all_chunks.extend(chunks)

        # Add to Chroma with metadata in smaller batches to avoid API limits
        if all_chunks:
            batch_size = 50  # Smaller batch size to avoid API rate limits
            ids = [f"chunk_{i}" for i in range(len(all_chunks))]
            texts = [c["text"] for c in all_chunks]
            metadatas = [c["metadata"] for c in all_chunks]
            
            for i in range(0, len(all_chunks), batch_size):
                end_idx = min(i + batch_size, len(all_chunks))
                batch_ids = ids[i:end_idx]
                batch_texts = texts[i:end_idx]
                batch_metadatas = metadatas[i:end_idx]
                
                try:
                    db.add(documents=batch_texts, metadatas=batch_metadatas, ids=batch_ids)
                    print(f"Added batch {i//batch_size + 1}: {len(batch_ids)} documents")
                except Exception as e:
                    print(f"Error adding batch {i//batch_size + 1}: {e}")
                    # Continue with other batches
            
            print(f"Rebuilt DB with {len(all_chunks)} structured chunks + metadata")
        else:
            print("No chunks to add — check document format")
    else:
        print("Database already populated. Skipping rebuild.")
        
except Exception as e:
    print(f"Error checking/building database: {e}")
    print("Continuing with existing database state...")

print("Final DB Count:", db.count())


# ===========================
#  TOOLS (LangChain compatible)
# ===========================


def detect_and_translate(text: str) -> dict:
    """Detect language and translate to English if needed."""
    prompt = f"""
You are a language detector and translator.
Task:
1. Detect the language of the input text (Sinhala, Tamil, or English).
2. If not English, translate it to English.
3. Return JSON: {{"original": "...", "detected_lang": "si/ta/en", "english": "..."}}

TEXT: {text}
"""
    response = model.generate_content(prompt)
    raw = response.text.strip()
    clean = re.sub(r"^```(json)?|```$", "", raw, flags=re.MULTILINE).strip()
    try:
        return json.loads(clean)
    except:
        # Fallback
        return {"original": text, "detected_lang": "en", "english": text}


def extract_travel_legs(query: str) -> list:
    """Extract ordered travel legs from natural language query."""
    prompt = f"""
You are a travel route extractor.
Your task: Given a passenger query, extract all travel legs as a list of start and end locations in the exact order mentioned.

Rules:
- Each leg must have a clear "start → end".
- Split multiple hops into separate legs.
- Ignore time or extra details like 'at 6 PM'.
- Return ONLY a JSON list of strings: ["Start to End", "Start2 to End2", ...]

QUESTION: {query}
"""
    response = model.generate_content(prompt)
    raw = response.text.strip()
    clean = re.sub(r"^```(json)?|```$", "", raw, flags=re.MULTILINE).strip()
    try:
        return json.loads(clean)
    except Exception as e:
        raise ValueError(f"Failed to parse legs: {e}")


def retrieve_transport_passages(query_leg: str, top_k: int = 5) -> list:
    """Retrieve using metadata for EXACT origin/destination match."""
    try:
        # Parse "Colombo to Kegalle" → origin="Colombo", destination="Kegalle"
        if " to " in query_leg:
            parts = query_leg.split(" to ", 1)
            origin = parts[0].strip()
            destination = parts[1].strip()
            
            # EXACT metadata match
            res = db.query(
                query_texts=[query_leg],  # Still use for ranking
                n_results=top_k,
                where={
                    "$and": [
                        {"origin": {"$eq": origin}},
                        {"destination": {"$eq": destination}}
                    ]
                }
            )
        else:
            res = db.query(query_texts=[query_leg], n_results=top_k)
        
        passages = res["documents"][0] if res["documents"] else []
        print(f"Retrieved {len(passages)} passages for {query_leg} via metadata filter")  # 👈
        return passages
    except Exception as e:
        print(f"Retrieval error: {e}")
        return []

def generate_transport_answer(query: str, passages: list) -> str:
    """Generate a natural language answer using retrieved passages. Handles both buses and trains."""
    prompt = f"""
You are a helpful assistant for Sri Lanka public transport (buses and trains).
Use ONLY the passages below to answer the question.

RULES:
- Answer questions about BOTH buses AND trains based on the provided passages.
- If user asks for "buses" without specifying type → list ALL buses (both Luxury and Normal).
- If user asks for "trains" → show train schedules with train names/numbers.
- If user asks for "luxury" or "normal" → filter accordingly.
- For trains: Show train name/number, departure, arrival, and stops.
- For buses: Show bus number, service type, departure, arrival.
- If no buses/trains match → say: "No [luxury/normal/trains] found on this route."
- NEVER say "I don't know" or "I only provide bus information" — be precise and confident.
- ALWAYS format output clearly with headings, bullet points, and emojis.
- If listing many buses (e.g., > 10), group by service type and show only TOP 5-10 per group.
- After showing samples, add: "... and X more. Say 'after 6 PM' or 'luxury only' to filter."
- Include travel time if available.
- NEVER dump raw lists — always summarize and format for readability.

FORMAT EXAMPLES:
Buses: "Yes! Here are buses from Colombo to Galle:
• EX001 (Luxury) — Departs 5:00, Arrives 7:15
• NB-1234 (Normal) — Departs 5:30, Arrives 8:00"

Trains: "Yes! Here are trains from Colombo to Badulla:
🚂 T009 (Night Mail) — Departs 21:30, Arrives 07:15 (+1 day)
   Stops: Kandy, Nanu Oya, Haputale"

QUESTION: {query}
"""
    for i, passage in enumerate(passages, 1):
        passage_oneline = passage.replace("\n", " ")
        prompt += f"\nPASSAGE {i}: {passage_oneline}"

    response = model.generate_content(prompt)
    return response.text

def get_realtime_train_status(route: str) -> str:
    """Placeholder for real-time train API."""
    return f"Real-time data for '{route}' is not yet integrated. Check 1919 or station display."



import requests
from typing import Optional, Dict, Any

def get_train_location(train_id: str) -> Optional[Dict[str, Any]]:
    """Fetch real-time location of a train by ID from Sri Lanka Railways API."""
    try:
        url = f"http://localhost:4000/api/v1/location/{train_id}"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Train API error: {response.status_code} for train {train_id}")
            return None
    except Exception as e:
        print(f"Train API exception: {e}")
        return None

def get_all_trains() -> Optional[List[Dict[str, Any]]]:
    """Fetch list of all trains (for route matching). Falls back to embedded data if API unavailable."""
    try:
        url = "http://localhost:4000/api/v1/trains"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Train API error: {response.status_code}, using embedded data")
            return None
    except Exception as e:
        print(f"Train API exception: {e}, using embedded data")
        return None
    
def get_train_name_by_id(train_id: str) -> str:
    """Get train name by ID from /trains endpoint."""
    all_trains = get_all_trains()
    if all_trains:
        for train in all_trains:
            if train.get("trainId") == train_id:
                return train.get("trainName", f"Train {train_id}")
    return f"Train {train_id}"
    

def extract_train_info(query: str) -> dict:
    """Extract train ID or route from query. Returns {'train_id': '1023'} or {'route': 'Colombo to Kandy'}."""
    prompt = f"""
You are a train information extractor.
Given a user query about Sri Lanka trains, extract either:
- A train ID (e.g., "1023", "IC120", "Rajadhani")
- OR a route (e.g., "Colombo to Kandy", "Galle to Matara")

Return JSON: {{"train_id": "string or null", "route": "string or null"}}

QUERY: {query}
"""
    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()
        clean = re.sub(r"^```(json)?|```$", "", raw, flags=re.MULTILINE).strip()
        return json.loads(clean)
    except Exception as e:
        print(f"Train info extraction failed: {e}")
        return {"train_id": None, "route": None}
    

def is_timetable_list_request(query: str) -> bool:
    """Detect if user is asking for list of available timetables."""
    keywords = [
        "timetable", "schedule", "list", "what do you have", "available",
        "වේලාසටහන්", "ලැයිස්තුව", "මොනවාද", "තියෙනවා", "පවතින",
        "பட்டியல்", "என்ன", "உள்ளது", "கிடைக்கும்", "திட்டம்"
    ]
    query_lower = query.lower()
    return any(kw in query_lower for kw in keywords)


# ===========================
# STATE
# ===========================
class TransportState(TypedDict):
    original_query: str                 # just overwrite
    english_query: str                  # overwrite
    detected_language: str              # overwrite
    travel_legs: List[str]              # can keep operator.add if you want accumulation
    retrieved_passages: List[str]       # same here
    final_answer: str                   # overwrite
    needs_realtime: Annotated[bool, or_reducer]
    errors: List[str]                   # keep operator.add to collect multiple errors
    is_handled: Annotated[bool, or_reducer]


# ===========================
# NODES (Graph Functions)
# ===========================
def translate_query_node(state: TransportState) -> TransportState:
    result = detect_and_translate(state["original_query"])
    return {
        **state,
        "english_query": result["english"],
        "detected_language": result["detected_lang"]
    }

def extract_legs_node(state: TransportState) -> TransportState:
    try:
        legs = extract_travel_legs(state["english_query"])
        print(f"Extracted legs: {legs}")
        return {**state, "travel_legs": legs}
    except Exception as e:
        return {**state, "errors": state.get("errors", []) + [f"Leg extraction failed: {str(e)}"]}

def retrieve_passages_node(state: TransportState) -> TransportState:
    all_passages = []
    for leg in state["travel_legs"]:
        passages = retrieve_transport_passages(leg)
        print(f"Got {len(passages)} passages")
        if passages:
            print(f"   Sample: {passages[0][:100]}...") 
        all_passages.extend(passages)
    return {**state, "retrieved_passages": all_passages}

def generate_answer_node(state: TransportState) -> TransportState:
    try:
        answer = generate_transport_answer(state["english_query"], state["retrieved_passages"])
        return {**state, "final_answer": answer}
    except Exception as e:
        return {**state, "errors": state.get("errors", []) + [f"Answer generation failed: {str(e)}"]}

def check_for_realtime_node(state: TransportState) -> TransportState:
    keywords = ["now", "current", "live", "real-time", "delayed", "running late", "ජීවමාන", "தற்போதைய"]
    needs = any(kw in state["english_query"].lower() or kw in state["original_query"].lower() for kw in keywords)
    return {**state, "needs_realtime": needs}

def add_realtime_info_node(state: TransportState) -> TransportState:
    if not state["needs_realtime"]:
        return state
    realtime_msg = "\n\n🕒 " + get_realtime_train_status(" - ".join(state["travel_legs"][:1] or ["any route"]))
    updated_answer = state["final_answer"] + realtime_msg
    return {**state, "final_answer": updated_answer}

def handle_small_talk_node(state: TransportState) -> TransportState:
    """Detect greetings/thanks and respond warmly without running RAG."""
    greetings = [
        "hi", "hello", "hey", "howdy", "greetings",
        "thank", "thanks", "thx", "appreciate", "nice",
        "good job", "well done", "great", "awesome",
        "ස්තුතියි", "ඔයාට", "ආයුබෝවන්", "හායි", "හෙලෝ",
        "நன்றி", "நலமா", "வணக்கம்", "ஹாய்", "சூப்பர்"
    ]
    
    query_lower = state["english_query"].lower()
    original_lower = state["original_query"].lower()
    
    if any(g in query_lower or g in original_lower for g in greetings):
        if state["detected_language"] == "si":
            friendly_responses = [
                "👋 ආයුබෝවන්! ශ්‍රී ලංකාවේ පොදු ප්‍රවාහන නියමුවෙක් ලෙස මම ඔබට උදව් කිරීමට සූදානම්! ඔබට අවශ්‍ය දෙය මට අහන්න.",
                "🙏 ස්තුතියි! ගමන් මාර්ගයක් සැලසුම් කිරීමට උදව් අවශ්‍යද? මට අහන්න.",
                "😄 හායි! ඔබ බස් රථයකින් හෝ දුම්රියකින් යනවා නම්, මම ඔබ වෙනුවෙන් නියමුවෙමි!",
                "💛 ශ්‍රී ලංකා ප්‍රවාහන සහායකයා භාවිතා කළ ඔබට ස්තුතියි! අද ඔබට කොහෙන් උදව් කළ හැකිද?",
                "🚂🚌 ඔබ සූදානම් වූ විට මමත් සූදානම්! බස්, දුම්රිය, මාර්ග හෝ වේලාවන් ගැන අහන්න."
            ]
        elif state["detected_language"] == "ta":
            friendly_responses = [
                "👋 வணக்கம்! ஸ்ரீலங்கா பொது போக்குவரத்து உதவியாளராக உங்களுக்கு உதவ நான் தயாராக உள்ளேன்! என்னிடம் கேளுங்கள்.",
                "🙏 நன்றி! பயணத்தைத் திட்டமிட உதவி தேவையா? என்னிடம் கேளுங்கள்.",
                "😄 ஹாய்! பேருந்து அல்லது ரயிலில் செல்கிறீர்களா? நான் உங்களுக்காக அதை நிர்வகிக்கிறேன்!",
                "💛 ஸ்ரீலங்கா போக்குவரத்து உதவியாளரைப் பயன்படுத்தியதற்கு நன்றி! இன்று உங்களுக்கு எங்கே உதவ முடியும்?",
                "🚂🚌 நீங்கள் தயாராக இருக்கும்போது நானும் தயாராக இருக்கிறேன்! பேருந்து, ரயில், வழித்தடங்கள் அல்லது நேரங்களைப் பற்றி கேளுங்கள்."
            ]
        else:
            friendly_responses = [
                "👋 Hello! I'm here to help you with Sri Lanka transport schedules. Just ask me anything!",
                "🙏 You're very welcome! Need help planning a trip? Just ask.",
                "😄 Hi there! Whether you're going by bus or train, I’ve got your schedule ready.",
                "💛 Thank YOU for using Sri Lanka Transport Assistant! Where can I help you go today?",
                "🚂🚌 Ready when you are! Ask me about buses, trains, routes, or times."
            ]
        

        return {
            **state,
            "final_answer": random.choice(friendly_responses),
            "travel_legs": [],  
            "retrieved_passages": [],
            "is_handled": True 
        }
    

    return state
    

def translate_answer_back_node(state: TransportState) -> TransportState:
    """If user didn't ask in English, translate final_answer back to their language."""
    if state["detected_language"] in ["si", "ta"] and state["final_answer"].strip():
        target_lang = "Sinhala" if state["detected_language"] == "si" else "Tamil"
        prompt = f"""
Translate the following text into {target_lang}. Output ONLY the translation. No explanations. No notes. No English.

TEXT:
{state["final_answer"]}
"""
        try:
            response = model.generate_content(prompt)
            translated = response.text.strip()
            return {**state, "final_answer": translated}
        except Exception as e:
            print(f"Translation back failed: {e}")
            return state
    return state   


def fetch_realtime_train_status_node(state: TransportState) -> TransportState:
    """If query is about trains, fetch real-time status and respond."""
    # Check if query is train-related
    train_keywords = ["train", "දුම්රිය", "ரயில்", "rail", "loco", "engine"]
    query_lower = state["english_query"].lower()
    original_lower = state["original_query"].lower()

    is_train_query = any(kw in query_lower or kw in original_lower for kw in train_keywords)

    if not is_train_query:
        return state  # Not train-related → skip

    # Extract train ID or route
    train_info = extract_train_info(state["original_query"])
    train_id = train_info.get("train_id")
    route = train_info.get("route")

    status_msg = ""

    if train_id:
        location_data = get_train_location(train_id)
        if location_data:
            lat = location_data.get("latitude", "N/A")
            lon = location_data.get("longitude", "N/A")
            ts = location_data.get("timestamp", "unknown time")
            speed = location_data.get("speed", "N/A")
            
            train_name = get_train_name_by_id(train_id)
            status_msg = (
                f"🚂 {train_name} ({train_id}) is currently at Latitude: {lat}, Longitude: {lon} "
                f"as of {ts}. Speed: {speed} km/h."
            )
        else:
            status_msg = f"⚠️ Could not find real-time data for train {train_id}."
    elif route:
        # Fetch by route (get first train matching route)
        all_trains = get_all_trains()
        if all_trains:
            # Simple: find first train with route in name or description
            matching_train = None
            for train in all_trains:
                name = train.get("name", "").lower()
                if route.lower() in name:
                    matching_train = train
                    break
            if matching_train:
                location_data = get_train_location(matching_train.get("trainId"))
                if location_data:
                    lat = location_data.get("latitude", "N/A")
                    lon = location_data.get("longitude", "N/A")
                    ts = location_data.get("timestamp", "unknown time")
                    speed = location_data.get("speed", "N/A")
                    
                    train_name = get_train_name_by_id(train_id) 
                    status_msg = (
                        f"🚂 {train_name} ({train_id}) is currently at Latitude: {lat}, Longitude: {lon} "
                        f"as of {ts}. Speed: {speed} km/h."
                    )
                else:
                    status_msg = f"⚠️ No real-time data for {matching_train.get('name')}."
            else:
                status_msg = f"⚠️ No train found for route '{route}'."
        else:
            # Fallback: Use RAG system to search embedded train data
            print("Real-time train API unavailable, falling back to embedded train schedules")
            return {
                **state,
                "needs_realtime": False,
                "is_handled": False  # Let RAG system handle it
            }
    else:
        status_msg = "⚠️ Please specify a train ID or route (e.g., 'Colombo to Kandy')."

    # Set final answer and short-circuit RAG
    return {
        **state,
        "final_answer": status_msg,
        "travel_legs": [],  # Skip bus/timetable RAG
        "retrieved_passages": [],
        "is_handled": True 
    }


def list_timetables_node(state: TransportState) -> TransportState:
    """If user asks for available timetables, return a friendly list."""
    if not is_timetable_list_request(state["original_query"]):
        return state  # Not a timetable list request → skip

    # Generate response in user's language
    if state["detected_language"] == "si":
        header = "📚 මගේ සතු වේලාසටහන් ලැයිස්තුව:"
        footer = "ඔබට අවශ්‍ය මාර්ගය ගැන පහතින් අහන්න!"
    elif state["detected_language"] == "ta":
        header = "📚 என்னிடம் உள்ள பட்டியல்கள்:"
        footer = "தேவையான வழித்தடத்தைக் கேளுங்கள்!"
    else:
        header = "📚 Here are the timetables I have:"
        footer = "Ask me about any route below!"

    # Format list
    items = "\n".join([f"• {title}" for title in TIMETABLE_TITLES])
    response = f"{header}\n{items}\n\n{footer}"

    return {
        **state,
        "final_answer": response,
        "travel_legs": [],  # Skip RAG
        "retrieved_passages": []
    }


# ===========================
# BUILD GRAPH
# ===========================
def create_transport_graph():
    workflow = StateGraph(TransportState)

    workflow.add_node("translate", translate_query_node)
    workflow.add_node("handle_small_talk", handle_small_talk_node)
    workflow.add_node("list_timetables", list_timetables_node)
    workflow.add_node("fetch_realtime_train", fetch_realtime_train_status_node)
    workflow.add_node("extract_legs", extract_legs_node)
    workflow.add_node("retrieve_passages", retrieve_passages_node)
    workflow.add_node("generate_answer", generate_answer_node)
    workflow.add_node("check_realtime", check_for_realtime_node)
    workflow.add_node("add_realtime", add_realtime_info_node)
    workflow.add_node("translate_back", translate_answer_back_node)

    workflow.set_entry_point("translate")

    # Start linearly
    workflow.add_edge("translate", "handle_small_talk")




    workflow.add_conditional_edges(
        "handle_small_talk",
        lambda state: bool(state.get("final_answer")), 
        {
            True: "translate_back",    
            False: "list_timetables"  
        }
    )


    workflow.add_conditional_edges(
        "list_timetables",
        lambda state: bool(state.get("final_answer")),
        {
            True: "translate_back",     
            False: "fetch_realtime_train" 
        }
    )


    workflow.add_conditional_edges(
        "fetch_realtime_train",
        lambda state: bool(state.get("final_answer")),
        {
            True: "translate_back",      
            False: "extract_legs"   
        }
    )


    workflow.add_edge("extract_legs", "retrieve_passages")
    workflow.add_edge("retrieve_passages", "generate_answer")
    workflow.add_edge("generate_answer", "check_realtime")
    workflow.add_edge("check_realtime", "add_realtime")
    workflow.add_edge("add_realtime", "translate_back")
    workflow.add_edge("translate_back", END)

    return workflow.compile()   




import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional


# ===========================
#  FastAPI Setup
# ===========================
app = FastAPI(title="Sri Lanka Transport Agent")

# Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define request/response models
class QueryRequest(BaseModel):
    query: str

class AgentResponse(BaseModel):
    original_query: str
    detected_language: str
    travel_legs: List[str]
    final_answer: str
    errors: List[str]


# Initialize graph once at startup
transport_graph = create_transport_graph()

@app.post("/ask", response_model=AgentResponse)
def ask_transport_agent(request: QueryRequest):
    try:
        print(f"Received request: {request.query}")
        
        # Initialize state
        initial_state: TransportState = {
            "original_query": request.query,
            "english_query": "",
            "detected_language": "",
            "travel_legs": [],
            "retrieved_passages": [],
            "final_answer": "",
            "needs_realtime": False,
            "errors": [],
            "is_handled": False,
        }

        print("Initial state created, running transport graph...")
        
        # Run agent
        try:
            result = transport_graph.invoke(initial_state)
            print(f"Graph execution completed: {result}")
        except Exception as graph_error:
            print(f"Error in graph execution: {graph_error}")
            import traceback
            traceback.print_exc()
            # Return a fallback response
            return AgentResponse(
                original_query=request.query,
                detected_language="en",
                travel_legs=[],
                final_answer=f"Sorry, I encountered an error processing your request: {str(graph_error)}",
                errors=[str(graph_error)]
            )

        # Return structured response
        return AgentResponse(
            original_query=result["original_query"],
            detected_language=result["detected_language"],
            travel_legs=result["travel_legs"],
            final_answer=result["final_answer"],
            errors=result["errors"]
        )

    except Exception as e:
        print(f"Outer exception in ask_transport_agent: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Agent failed: {str(e)}")
    

from fastapi.staticfiles import StaticFiles
import os

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(script_dir, "static")

app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)