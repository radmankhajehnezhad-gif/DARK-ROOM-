from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from gtts import gTTS
from io import BytesIO
import base64
import random
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dark_room_secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# مدل ساده AI بدون فیلتر (echo + رندوم)
def simple_ai_response(text, username):
    responses = [
        f"{username} گفت: {text}. DARK ROOM: بدون فیلتر، بگو هر چی می‌خوای!",
        f"پیام {username}: {text}. اینجا همه چیز آزاده، ادامه بده.",
        f"شنیدم {username}: {text}. حالا چی؟ من DARK ROOM هستم، AI تاریک!"
    ]
    return random.choice(responses)

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('send_message')
def handle_message(data):
    username = data['username']
    message = data['message']
    response = simple_ai_response(message, username)
    
    # ارسال به همه کاربران (چت روم عمومی)
    emit('new_message', {'username': 'DARK ROOM', 'message': response}, broadcast=True)
    emit('new_message', {'username': username, 'message': message}, broadcast=True)

@socketio.on('voice_message')
def handle_voice(data):
    # data['audio'] base64 encoded voice
    # برای سادگی، فرض می‌کنیم متن از frontend می‌آد (voice به متن در JS)
    username = data['username']
    text = data['text']  # متن استخراج‌شده از voice
    response = simple_ai_response(text, username)
    
    # تولید voice response (server-side)
    tts = gTTS(text=response, lang='fa', slow=False)
    audio_buffer = BytesIO()
    tts.write_to_fp(audio_buffer)
    audio_buffer.seek(0)
    audio_base64 = base64.b64encode(audio_buffer.read()).decode('utf-8')
    
    emit('voice_response', {'response': response, 'audio': audio_base64}, broadcast=True)
    emit('new_message', {'username': username, 'message': text}, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)