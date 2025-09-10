from pymongo import MongoClient
from uuid import uuid4
import requests
import random
from datetime import datetime

config = {
    "language": "English",
    "topics": ["tech news", "fitness tips", "AI thoughts", "funny stuff", "life hacks",
               "music opinions", "relationship takes", "celebrity drama", "memes", "food cravings"],
    "numUsers": 5,
    "numPosts": 10,
    "commentRange": [0, 12],
    "generationApi": "http://localhost:11434/api/generate",
    "generationModel": "mistral",
    "mongoUri": "mongodb+srv://social-app:JgFJRiQss8bOKaai@cluster0.fnquk.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
}

def generate_text(prompt, max_tokens=100):
    r = requests.post(config["generationApi"], json={
        "model": config["generationModel"],
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 1.5, "num_predict": max_tokens}
    })
    return r.json()["response"].strip()

def generate_user():
    name = generate_text(f"(talk in {config['language']}) Give a realistic full name.", 20)
    username = generate_text(f"Make a unique username for {name}.", 10)
    return {
        "name": name,
        "username": username,
        "email": f"{username.lower().replace(' ', '')}@example.com",
        "profileImage": f"https://i.pravatar.cc/150?u={username}"
    }

def generate_post(author, users):
    topic = random.choice(config["topics"])
    title = generate_text(f"(talk in {config['language']}) Post title about {topic}.", 15)
    body = generate_text(f"(talk in {config['language']}) Short casual post: {title}", 100)

    comments = []
    for _ in range(random.randint(*config["commentRange"])):
        commenter = random.choice(users)
        text = generate_text(f"(talk in {config['language']}) Short comment on {title}", 14)
        comments.append({
            "id": str(uuid4()),
            "author": commenter["username"],
            "text": text,
            "createdAt": datetime.utcnow()
        })

    post = {
        "title": title,
        "body": body,
        "author": author["username"],
        "createdAt": datetime.utcnow(),
        "comments": comments
    }
    if random.random() < 0.5:
        post["images"] = [f"https://picsum.photos/800/600?random={random.randint(0,10000)}"]
    return post

def run_generation():
    client = MongoClient(config["mongoUri"])
    db = client["social_db"]
    users_col, posts_col = db["users"], db["posts"]

    users = [generate_user() for _ in range(config["numUsers"])]
    users_col.insert_many(users)
    for u in users:
        print("User:", u["username"])

    posts = [generate_post(random.choice(users), users) for _ in range(config["numPosts"])]
    posts_col.insert_many(posts)
    for p in posts:
        print("Post:", p["title"])

    client.close()
    print("Data generation complete.")

if __name__ == "__main__":
    run_generation()
