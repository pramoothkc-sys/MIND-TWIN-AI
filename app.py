from flask import Flask, render_template, jsonify, request
import datetime
import json

app = Flask(__name__)

# Data Stores
USERS = {
    "rishi@mindtwin.ai": {
        "name": "Rishi",
        "email": "rishi@mindtwin.ai",
        "age": 24,
        "age_group": "adult", # "youth", "adult", "senior"
        "joined": "2026-01-15"
    }
}

STORIES = [
    {
        "id": 1,
        "name": "Anaya R.",
        "role": "Teen user (16), 4 months",
        "age_group": "youth",
        "quote": "I stopped dreading study stress — Mindy gives me quick 2-minute break reminders between homework!",
        "avatar_gradient": "linear-gradient(135deg, #FFB27A, #F2789A)",
        "mood": "Calm",
        "days_streak": 120
    },
    {
        "id": 2,
        "name": "Devraj K.",
        "role": "Working Professional (34), 9 months",
        "age_group": "adult",
        "quote": "Seeing sleep and work stress on the same chart made a pattern obvious I'd missed for a year.",
        "avatar_gradient": "linear-gradient(135deg, #5FCB9B, #8C7EE8)",
        "mood": "Reflective",
        "days_streak": 270
    },
    {
        "id": 3,
        "name": "Sofia L.",
        "role": "Senior Community Member (62), 2 months",
        "quote": "The high-contrast view and voice features make morning routine tracking so soothing and simple.",
        "avatar_gradient": "linear-gradient(135deg, #F2789A, #FFB27A)",
        "mood": "Grateful",
        "days_streak": 60
    }
]

ROUTINES = [
    {
        "user_email": "rakshu@mindtwin.ai",
        "date": "2026-08-10",
        "morning_energy": "8/10",
        "focus_hours": "6 hrs",
        "winddown_activity": "Reading",
        "sleep_hours": "7.5 hrs",
        "stress_level": "Low",
        "summary": "Balanced day with steady energy and relaxed evening."
    }
]

CHECKINS = [
    {"user": "Rakshu", "mood": "Good", "color": "#6C5CE0", "timestamp": "2026-08-10 08:30:00"}
]

# AI Routine Questions Bank customized by Age Group
AI_QUESTIONS = {
    "youth": [
        "Hey star! 🌟 What time did you wake up today and how energized are you feeling (1-10)?",
        "Did you get your study and play time balanced today? Tell me about your favorite part of the day!",
        "Any exam or school stress popping up? Let's take a 1-minute breather together!",
        "What time are you planning to wind down for bed tonight for maximum power tomorrow?"
    ],
    "adult": [
        "Good day! ☀️ How is your focus and energy level this morning?",
        "How are you managing your work-life balance and stress today?",
        "Have you taken a hydration or movement break in your routine yet?",
        "How many hours of restful sleep did you get last night, and what's your evening wind-down plan?"
    ],
    "senior": [
        "Warm greetings! 🌸 How comfortable and rested are you feeling today?",
        "Did you enjoy a refreshing walk, stretch, or favorite activity this morning?",
        "Have you taken your daily vitamins/routine notes and stayed nicely hydrated?",
        "What quiet activity brings you peace and joy as evening approaches?"
    ]
}

def determine_age_group(age):
    try:
        age_val = int(age)
        if age_val < 18:
            return "youth"
        elif age_val <= 50:
            return "adult"
        else:
            return "senior"
    except (ValueError, TypeError):
        return "adult"

@app.route("/")
def index():
    return render_template("index.html", stories=STORIES, total_users="12,400+")

@app.route("/stories")
def stories_page():
    return render_template("stories.html", stories=STORIES)

@app.route("/api/auth/signup", methods=["POST"])
def api_signup():
    data = request.get_json() or {}
    name = data.get("name", "User").strip() or "User"
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    age = data.get("age", 25)
    
    age_group = determine_age_group(age)
    
    if not email:
        email = f"{name.lower().replace(' ', '')}@mindtwin.ai"
        
    USERS[email] = {
        "name": name,
        "email": email,
        "age": age,
        "age_group": age_group,
        "joined": datetime.date.today().isoformat()
    }
    
    return jsonify({
        "success": True,
        "message": f"Account created for {name}! Loaded personalized {age_group.upper()} experience.",
        "user": {
            "name": name,
            "email": email,
            "age": age,
            "age_group": age_group,
            "avatar_initial": name[0].upper()
        }
    })

@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    name = data.get("name", "").strip()
    age = data.get("age")
    
    user = USERS.get(email)
    if not user:
        # Create lightweight session user if not existing
        name = name if name else (email.split("@")[0].capitalize() if email else "Guest")
        age_group = determine_age_group(age) if age else "adult"
        user = {
            "name": name,
            "email": email or "user@mindtwin.ai",
            "age": age or 28,
            "age_group": age_group,
            "joined": datetime.date.today().isoformat()
        }
        USERS[user["email"]] = user
        
    return jsonify({
        "success": True,
        "message": f"Welcome back, {user['name']}!",
        "user": {
            "name": user["name"],
            "email": user["email"],
            "age": user.get("age", 28),
            "age_group": user.get("age_group", "adult"),
            "avatar_initial": user["name"][0].upper()
        }
    })

@app.route("/api/auth/social", methods=["POST"])
def api_social_login():
    data = request.get_json() or {}
    provider = data.get("provider", "Google") # Google, Apple, Android
    name = data.get("name", "Connected User")
    age = data.get("age", 25)
    age_group = determine_age_group(age)
    
    return jsonify({
        "success": True,
        "message": f"Successfully authenticated via {provider}!",
        "user": {
            "name": name,
            "email": f"{name.lower().replace(' ', '')}@{provider.lower()}.com",
            "age": age,
            "age_group": age_group,
            "avatar_initial": name[0].upper(),
            "provider": provider
        }
    })

@app.route("/api/ai/chat", methods=["POST"])
def api_ai_chat():
    data = request.get_json() or {}
    user_message = data.get("message", "").strip()
    age_group = data.get("age_group", "adult")
    user_name = data.get("user_name", "Friend")
    
    # Built-in AI Companion Logic adapted by Age Group & Context
    lower_msg = user_message.lower()
    
    if "routine" in lower_msg or "daily" in lower_msg:
        questions = AI_QUESTIONS.get(age_group, AI_QUESTIONS["adult"])
        reply = f"Let's review your daily routine, {user_name}! 📋 {questions[0]}"
    elif "tired" in lower_msg or "sleep" in lower_msg:
        if age_group == "youth":
            reply = f"Rest is super power for your brain, {user_name}! 🚀 Try dimming your phone screen 30 mins before bed."
        elif age_group == "senior":
            reply = f"A gentle evening chamomile tea and light stretching can work wonders for your sleep, {user_name}. ☕🌸"
        else:
            reply = f"Your body might be asking for a recovery break, {user_name}. Aim for 7.5 hours tonight to restore your peak focus!"
    elif "stress" in lower_msg or "anxious" in lower_msg:
        reply = f"I hear you, {user_name}. Take a slow deep breath with me... Inhale for 4 seconds, hold for 4, and exhale for 4. 🌿 You've got this!"
    else:
        if age_group == "youth":
            reply = f"That's awesome to share! 🌟 Mindy is tracking your vibe. How's school or your favorite goal going today?"
        elif age_group == "senior":
            reply = f"Thank you for sharing with me, {user_name}. 🌷 I'm recording your reflection in your daily wellness memory book."
        else:
            reply = f"I've updated your daily twin memory log with that detail, {user_name}. How does your energy feel right now?"
            
    return jsonify({
        "success": True,
        "reply": reply,
        "timestamp": datetime.datetime.now().strftime("%I:%M %p")
    })

@app.route("/api/ai/routine", methods=["POST"])
def api_save_routine():
    data = request.get_json() or {}
    user_email = data.get("user_email", "guest@mindtwin.ai")
    morning_energy = data.get("morning_energy", "7/10")
    focus_hours = data.get("focus_hours", "6 hrs")
    winddown = data.get("winddown_activity", "Relaxing")
    sleep_hours = data.get("sleep_hours", "7 hrs")
    stress = data.get("stress_level", "Moderate")
    notes = data.get("notes", "")
    
    routine_record = {
        "user_email": user_email,
        "date": datetime.date.today().isoformat(),
        "morning_energy": morning_energy,
        "focus_hours": focus_hours,
        "winddown_activity": winddown,
        "sleep_hours": sleep_hours,
        "stress_level": stress,
        "notes": notes,
        "summary": f"Routine saved on {datetime.date.today().strftime('%b %d, %Y')} with {morning_energy} morning energy."
    }
    ROUTINES.append(routine_record)
    
    return jsonify({
        "success": True,
        "message": "Your daily routine data has been securely saved by your AI Twin!",
        "routine": routine_record
    })

if __name__ == "__main__":
    print("\n" + "="*60)
    print(" MindTwin AI Server Running!")
    print(" Access application at: http://127.0.0.1:5000")
    print(" Stories direct link:   http://127.0.0.1:5000/#stories")
    print("="*60 + "\n")
    app.run(debug=True, port=5000)
