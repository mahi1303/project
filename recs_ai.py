# recs_ai.py
from googleapiclient.discovery import build

# ← Hardcode your API key directly here
YOUTUBE_API_KEY = ""

def fetch_youtube_links(query, max_results=2):
    """
    Fetch live YouTube videos for a given search query
    """
    if not YOUTUBE_API_KEY:
        # fallback: just return a search link if key is missing
        return [f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"]
    
    youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)
    search_response = youtube.search().list(
        q=query,
        part="snippet",
        type="video",
        maxResults=max_results
    ).execute()

    links = []
    for item in search_response.get("items", []):
        video_id = item["id"]["videoId"]
        links.append(f"https://www.youtube.com/watch?v={video_id}")
    return links

def get_learning_recs(weak_topics, language="Python"):
    """
    Returns live, curated learning resources for weak topics.
    """
    resources = {}
    for topic in weak_topics:
        search_query = f"{language} {topic} tutorial"

        # Live YouTube videos
        videos = fetch_youtube_links(search_query)

        # Google search links for articles
        articles = [f"https://www.google.com/search?q={language}+{topic.replace(' ', '+')}+article"]

        # Official docs (basic fallback per language)
        docs = []
        if language.lower() == "python":
            docs.append(f"https://docs.python.org/3/search.html?q={topic.replace(' ', '+')}")
        elif language.lower() == "java":
            docs.append(f"https://docs.oracle.com/javase/8/docs/api/?search={topic.replace(' ', '+')}")
        elif language.lower() == "javascript":
            docs.append(f"https://developer.mozilla.org/en-US/search?q={topic.replace(' ', '+')}")
        else:
            docs.append(f"https://www.google.com/search?q={language}+{topic}+official+docs")

        resources[topic] = {
            "videos": videos,
            "articles": articles,
            "docs": docs
        }

    return resources