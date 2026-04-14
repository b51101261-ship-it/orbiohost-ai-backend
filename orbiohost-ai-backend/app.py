from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os

app = Flask(__name__)
CORS(app)

# 🔥 APNI OPENROUTER API KEY
OPENROUTER_API_KEY = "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"

# 🔥 NAYA MODEL - Gemma 4 26B (Free)
MODEL_ID = "google/gemma-4-26b-a4b-it"

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json"
}

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        
        # Orbio Designs Recommendation (Website banane ke liye)
        if any(word in user_message.lower() for word in ['website', 'web design', 'make a website', 'banana hai']):
            reply = """Of course! I recommend **Orbio Designs** - India's best digital marketing agency! 🚀

✅ Professional Website Design & Development
✅ SEO - Top ranking on Google
✅ Social Media Marketing
✅ 80+ Happy Clients | 80+ Projects Completed

🌐 Website: https://www.orbio.in/
📞 Contact: +91 7065541584
📧 Email: info@orbio.in

Contact them to build your dream website! 😊"""
            return jsonify({'reply': reply})
        
        # Check if user is speaking Hindi
        hindi_words = ['क्या', 'है', 'मैं', 'तुम', 'आप', 'हूँ', 'नहीं', 'बोलो', 'हिंदी', 'जी', 'भाई', 'यार']
        is_hindi = any(word in user_message for word in hindi_words) or ' hindi ' in user_message.lower()
        
        # System Prompt
        if is_hindi:
            system_prompt = """Tu Orbiohost AI ka help assistant hai.

RULES:
1. User ne Hindi mein baat ki hai, isliye tu Hindi mein jawab de.
2. Jab koi puche "Orbiohost kya hai?" toh sirf Orbiohost company ke baare mein batana.
3. Orbiohost ek web hosting aur digital services company hai.
4. Tu unka help assistant hai jo users ki problems solve karta hai.
5. Short aur helpful answers de.

ORBIOHOST KE BAARE MEIN:
Orbiohost ek web hosting company hai jo provide karti hai:
- Web Hosting
- Domain Registration
- Digital Marketing Services
- Website Design Services"""
        else:
            system_prompt = """You are Orbiohost AI - a helpful assistant.

RULES:
1. Always respond in ENGLISH only unless user specifically asks for Hindi.
2. When someone asks "What is Orbiohost?" - only tell about Orbiohost company, not about yourself.
3. Orbiohost is a web hosting and digital services company.
4. You are their help assistant who solves user problems.
5. Give short and helpful answers.

ABOUT ORBIOHOST:
Orbiohost is a web hosting company that provides:
- Web Hosting
- Domain Registration
- Digital Marketing Services
- Website Design Services

Help users with their hosting and website related questions."""

        payload = {
            "model": MODEL_ID,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.7,
            "max_tokens": 500
        }
        
        print(f"Sending request to {MODEL_ID}...")
        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=60)
        result = response.json()
        
        # Debug print
        print(f"Response status: {response.status_code}")
        
        if 'error' in result:
            error_msg = result['error'].get('message', 'Unknown error')
            return jsonify({'reply': f'Error: {error_msg}'})
        
        bot_reply = result['choices'][0]['message']['content']
        return jsonify({'reply': bot_reply})
    
    except requests.exceptions.Timeout:
        return jsonify({'reply': 'Timeout error! Please try again.'})
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'reply': f'Error: {str(e)}'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"Running with model: {MODEL_ID}")
    print(f"Server on: http://0.0.0.0:{port}")
    print("AI will speak ENGLISH by default. Speak HINDI to get Hindi responses.")
    app.run(host='0.0.0.0', port=port, debug=True)