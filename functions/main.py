import os
import json
from firebase_functions import https_fn, options
from firebase_admin import initialize_app, firestore
import firebase_admin
import google.generativeai as genai
# Load environment variables
# load_dotenv() # Firebase Functions loads .env automatically


# Initialize Firebase Admin
# In Cloud Functions, initialize_app() works without arguments automatically.
initialize_app()
# Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
EMBEDDING_MODEL_NAME = "models/text-embedding-004"

# Initialize Firebase
if not firebase_admin._apps:
    firebase_admin.initialize_app()

# db = firestore.client() # Not used in LLM search mode

# Initialize Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

import requests

# ... (Previous imports remain, ensure requests is imported)

@https_fn.on_request(
    cors=options.CorsOptions(cors_origins="*", cors_methods=["post"]),
    region="us-central1",
    memory=1024,
    timeout_sec=120,
)
def search(req: https_fn.Request) -> https_fn.Response:
    """
    Search for movies using Gemini LLM knowledge + TMDB API.
    """
    try:
        # Parse Request Body
        try:
            data = req.get_json()
        except Exception:
            return https_fn.Response(json.dumps({"error": "Invalid JSON"}), status=400, mimetype='application/json')
            
        query_text = data.get('query')
        if not query_text:
            return https_fn.Response(json.dumps({"error": "Query text is required"}), status=400, mimetype='application/json')

        # 1. Ask Gemini to identify the movie
        model = genai.GenerativeModel("gemini-2.5-flash") # Use Flash for speed
        
        prompt = f"""
        사용자가 영화의 한 장면을 묘사했습니다: "{query_text}"
        
        이 묘사에 해당하는 영화를 찾아주세요. 
        가장 가능성이 높은 영화 1~3개를 찾아서 아래 JSON 형식으로 알려주세요.
        
        [
            {{
                "title": "영화 제목 (한국어)",
                "original_title": "영화 원제 (영어/원어)",
                "year": "개봉 연도",
                "reason": "이 영화라고 생각하는 이유와 해당 장면에 대한 설명"
            }}
        ]
        
        JSON만 출력하세요.
        """
        
        try:
            # Generate content
            response = model.generate_content(prompt)
            text = response.text.replace("```json", "").replace("```", "").strip()
            candidates = json.loads(text)
        except Exception as e:
            print(f"Gemini generation failed: {e}")
            return https_fn.Response(json.dumps({"error": f"AI failed to identify movie: {str(e)}"}), status=500, mimetype='application/json')

        # 2. Fetch details (Poster) from TMDB for each candidate
        tmdb_api_key = os.getenv("TMDB_API_KEY")
        enriched_results = []
        
        for cand in candidates:
            try:
                # Search TMDB
                search_url = "https://api.themoviedb.org/3/search/movie"
                params = {
                    "api_key": tmdb_api_key,
                    "query": cand['title'], # Search by Korean title first
                    "language": "ko-KR"
                }
                tmdb_res = requests.get(search_url, params=params).json()
                
                # If no result, try original title
                if not tmdb_res.get('results'):
                    params['query'] = cand['original_title']
                    tmdb_res = requests.get(search_url, params=params).json()
                
                if tmdb_res.get('results'):
                    movie = tmdb_res['results'][0] # Get best match
                    enriched_results.append({
                        "id": str(movie['id']),
                        "movie_title": movie['title'],
                        "poster_path": movie.get('poster_path'),
                        "release_date": movie.get('release_date'),
                        "description": cand['reason'], # Use Gemini's explanation as description
                        "match_score": 90 # Mock score since LLM picked it
                    })
                else:
                    # Fallback if TMDB fails
                    enriched_results.append({
                        "id": "unknown",
                        "movie_title": cand['title'],
                        "poster_path": None,
                        "release_date": cand.get('year'),
                        "description": cand['reason'],
                        "match_score": 80
                    })
            except Exception as e:
                print(f"TMDB fetch failed for {cand['title']}: {e}")
                continue

        return https_fn.Response(json.dumps({"results": enriched_results}), mimetype='application/json')

    except Exception as e:
        print(f"Search error: {e}")
        return https_fn.Response(json.dumps({"error": str(e)}), status=500, mimetype='application/json')

