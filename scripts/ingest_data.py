import os
import json
import time
import requests
import firebase_admin
from firebase_admin import credentials, firestore
import google.generativeai as genai
from dotenv import load_dotenv
from tqdm import tqdm

# Load environment variables
load_dotenv()

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FIREBASE_CRED_PATH = os.getenv("FIREBASE_CRED_PATH") # Path to serviceAccountKey.json

# Configuration
TMDB_BASE_URL = "https://api.themoviedb.org/3"
GEMINI_MODEL_NAME = "gemini-3-pro-preview"
EMBEDDING_MODEL_NAME = "models/text-embedding-004"

# Initialize Firebase
if not firebase_admin._apps:
    if FIREBASE_CRED_PATH:
        cred = credentials.Certificate(FIREBASE_CRED_PATH)
        firebase_admin.initialize_app(cred)
    else:
        # Assumes default credentials (e.g. Google Cloud environment)
        firebase_admin.initialize_app()

db = firestore.client()

# Initialize Gemini
genai.configure(api_key=GEMINI_API_KEY)

def get_popular_movies(page=1):
    """Fetch popular movies from TMDB."""
    url = f"{TMDB_BASE_URL}/movie/popular"
    params = {
        "api_key": TMDB_API_KEY,
        "language": "ko-KR",
        "page": page
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        return response.json().get("results", [])
    else:
        print(f"Error fetching movies: {response.status_code}")
        return []

def generate_scene_descriptions(movie_title, overview):
    """Use Gemini to generate detailed scene descriptions."""
    model = genai.GenerativeModel(GEMINI_MODEL_NAME)
    
    prompt = f"""
    영화 제목: {movie_title}
    줄거리: {overview}
    
    위 영화의 주요 시각적 장면 5가지를 상세히 묘사해줘. 
    각 장면은 사용자가 "그 장면 뭐였지?" 하고 검색할 만한 인상적인 장면이어야 해.
    
    출력 형식 (JSON):
    [
        {{"scene_description": "장면 묘사 1..."}},
        {{"scene_description": "장면 묘사 2..."}},
        ...
    ]
    JSON만 출력해.
    """
    
    try:
        response = model.generate_content(prompt)
        # Simple cleanup to ensure JSON parsing
        text = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
    except Exception as e:
        print(f"Error generating descriptions for {movie_title}: {e}")
        return []

def generate_embedding(text):
    """Generate embedding for a given text."""
    try:
        result = genai.embed_content(
            model=EMBEDDING_MODEL_NAME,
            content=text,
            task_type="retrieval_document",
            title="Movie Scene"
        )
        return result['embedding']
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return None

def ingest_movies(pages=1):
    """Main function to ingest movies."""
    for page in range(1, pages + 1):
        print(f"Processing page {page}...")
        movies = get_popular_movies(page)
        
        for movie in tqdm(movies):
            movie_id = str(movie['id'])
            title = movie['title']
            overview = movie['overview']
            poster_path = movie.get('poster_path')
            release_date = movie.get('release_date')
            
            # Check if already exists to avoid re-processing (optional)
            doc_ref = db.collection('movies').document(movie_id)
            if doc_ref.get().exists:
                print(f"Skipping {title} (already exists)")
                continue

            print(f"Processing {title}...")
            
            # 1. Generate Scene Descriptions
            scenes = generate_scene_descriptions(title, overview)
            
            scene_data = []
            for scene in scenes:
                description = scene.get('scene_description')
                if description:
                    # 2. Generate Embedding
                    vector = generate_embedding(description)
                    if vector:
                        scene_data.append({
                            "description": description,
                            "vector": vector
                        })
                        # Sleep briefly to avoid hitting rate limits too hard
                        time.sleep(0.5)
            
            if not scene_data:
                print(f"No scenes generated for {title}")
                continue

            # 3. Store in Firestore
            # We store the movie metadata and the scenes.
            # Depending on query pattern, we might want a separate 'scenes' collection 
            # or store scenes as an array in the movie document.
            # For vector search, it's often better to have one document per vector if using native vector search,
            # but Firestore's new vector search supports vector fields in documents.
            # Let's store scenes as a subcollection 'scenes' for each movie, 
            # OR a top-level 'scenes' collection with a reference to the movie.
            # Let's go with a top-level 'scenes' collection for easier querying across all movies.
            
            # Save Movie Metadata
            doc_ref.set({
                "title": title,
                "overview": overview,
                "poster_path": poster_path,
                "release_date": release_date,
                "tmdb_id": movie['id']
            })
            
            # Save Scenes
            for i, scene in enumerate(scene_data):
                scene_id = f"{movie_id}_{i}"
                db.collection('scenes').document(scene_id).set({
                    "movie_id": movie_id,
                    "movie_title": title,
                    "description": scene['description'],
                    "embedding_field": scene['vector'] # Field name for vector search
                })
            
            print(f"Saved {title} with {len(scene_data)} scenes.")
            time.sleep(1) # Rate limit buffer

if __name__ == "__main__":
    # Example usage: ingest 1 page of popular movies
    ingest_movies(pages=1)
