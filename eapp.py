from flask import Flask, request, jsonify, render_template
from google.cloud import vision, translate_v2 as translate
import os
import base64
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = 'your-service-account.json'  # Or use API keys

vision_client = vision.ImageAnnotatorClient()
translate_client = translate.Client()

# Reality motivation database
MOTIVATIONS = {
    'joy': {'quote': '🎯 Keep this energy! UPSC toppers study 6+ hrs daily with smile.', 'solution': 'Complete 2 NCERT chapters today!'},
    'sorrow': {'quote': '💪 Every failure is UPSC prep step. 99% aspirants fail first attempt.', 'solution': 'Take 15min break, solve 20 PYQs.'},
    'anger': {'quote': '🔥 Channel frustration into Polity revision!', 'solution': 'Watch 1 Laxmikant video + make notes.'},
    'surprise': {'quote': '🧠 New discoveries = GS breakthroughs!', 'solution': 'Pick Environment/Disaster Mgmt topic today.'},
    'neutral': {'quote': '⚖️ Consistency beats intensity. Stick to plan.', 'solution': 'Follow 4hr daily schedule strictly.'}
}

MOTIVATIONS = {
    'joy': {
        'quote': '🎯 "471 self-taught devs quit jobs → full-time coding" (ZeroToMastery)',
        'solution': 'Build 1 LeetCode Medium + Deploy Flask app to Render NOW (2hrs)'
    },
    'sorrow': {
        'quote': '💪 "I failed programming 5x. Frustration FUELLED me" (freeCodeCamp)',
        'solution': 'Take 15min walk → Solve 10 HTML/CSS bugs from yesterday'
    },
    'anger': {
        'quote': '🔥 "90% junior devs get rejected 50x before first job"',
        'solution': 'Channel rage: Code 1 REST API endpoint + Test with Postman (1hr)'
    },
    'surprise': {
        'quote': '🧠 "Self-taught → ₹40LPA in 18 months" (Andrei Neagoie story)',
        'solution': 'New skill: Build 1 React component → Push to GitHub (90min)'
    },
    'neutral': {
        'quote': '⚖️ "Consistency > Talent. Code daily 2hrs = job in 6 months"',
        'solution': 'Today: 1hr Python practice + 1hr GitHub portfolio update'
    }
}

MOTIVATIONS = {
    'joy': {
        'quote': '🎯 Kanishak Kataria (AIR 1) studied 10-12hrs DAILY with smile!',
        'solution': 'Use this energy: Finish Polity NCERT Ch1-3 NOW'
    },
    'sorrow': {
        'quote': '💪 99.9% fail first attempt. Anudeep failed 5x before AIR 1',
        'solution': 'Take 10min walk → Solve 2015-2020 Polity PYQs (20 Qs)'
    },
    'anger': {
        'quote': '🔥 Awanish Sharan failed 10 state exams → AIR 77 UPSC!',
        'solution': 'Channel anger: Laxmikant Ch4-6 (Fundamental Rights) → 2hrs'
    },
    'surprise': {
        'quote': '🧠 Prateek Rao lost both parents → AIR ? 2021!',
        'solution': 'New topic: Environment → Shankar IAS Ch1-2 (1hr)'
    },
    'neutral': {
        'quote': '⚖️ Aakriti Sethi cleared LAST attempt (6th try)',
        'solution': '4hr plan: 2hr NCERT + 1hr The Hindu + 1hr PYQs'
    }
}


@app.route('/detect', methods=['POST'])  # Flask JSON parser
data = request.json  # Extracts base64_image + lang
image_data = base64.b64decode(data['image'].split(',')[1])  # Pure bytes

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/detect', methods=['POST'])
def detect():
    data = request.json
    image_data = base64.b64decode(data['image'].split(',')[1])
    
    # Google Vision emotion detection
    image = vision.Image(content=image_data)
    response = vision_client.face_detection(image=image)
    faces = response.face_annotations
    
faces = response.face_annotations  # Array of detected faces
if faces:  # Face found!
    emotions = [joy_score, sorrow_score, anger_score]  # [2, 0, 4] example
    max_emotion = max(emotions)  # Finds highest score (4=anger)
    
    if max_emotion == faces[0].joy_likelihood: emotion = 'joy'
    elif max_emotion == faces[0].sorrow_likelihood: emotion = 'sorrow'
    elif max_emotion == faces[0].anger_likelihood: emotion = 'anger'
    else: emotion = 'neutral'  # Default

    
    emotion = 'neutral'
    if faces:
        emotions = faces[0].joy_likelihood, faces[0].sorrow_likelihood, faces[0].anger_likelihood
        max_emotion = max(emotions)
        if max_emotion == faces[0].joy_likelihood: emotion = 'joy'
        elif max_emotion == faces[0].sorrow_likelihood: emotion = 'sorrow'
        elif max_emotion == faces[0].anger_likelihood: emotion = 'anger'
    
    # Translate motivation
    lang = data['lang']
    motivation = MOTIVATIONS.get(emotion, MOTIVATIONS['neutral'])
    if lang != 'en':
        result = translate_client.translate(motivation['quote'], target_language=lang)
        motivation['quote'] = result['translatedText']
    
    return jsonify({'emotion': emotion, 'motivation': motivation})

if __name__ == '__main__':
    app.run(debug=True)
