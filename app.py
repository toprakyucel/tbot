from flask import Flask, render_template, request, redirect, url_for
import json
import subprocess
import os
import signal

app = Flask(__name__)
CONFIG_FILE = 'config.json'
bot_process = None

# Ayarları yükle
def load_config():
    if not os.path.exists(CONFIG_FILE):
        return {"api_id": "", "api_hash": "", "insta_user": "", "insta_pass": "", "target": ""}
    with open(CONFIG_FILE, 'r') as f:
        return json.load(f)

@app.route('/')
def index():
    config = load_config()
    status = "Çalışıyor" if bot_process and bot_process.poll() is None else "Durduruldu"
    return render_template('index.html', config=config, status=status)

@app.route('/save', methods=['POST'])
def save():
    new_config = {
        "api_id": request.form.get('api_id'),
        "api_hash": request.form.get('api_hash'),
        "insta_user": request.form.get('insta_user'),
        "insta_pass": request.form.get('insta_pass'),
        "target": request.form.get('target')
    }
    with open(CONFIG_FILE, 'w') as f:
        json.dump(new_config, f)
    return redirect(url_for('index'))

@app.route('/start')
def start_bot():
    global bot_process
    if bot_process is None or bot_process.poll() is not None:
        # main.py dosyasını çalıştırır
        bot_process = subprocess.Popen(['python3', 'main.py'])
    return redirect(url_for('index'))

@app.route('/stop')
def stop_bot():
    global bot_process
    if bot_process:
        os.kill(bot_process.pid, signal.SIGTERM)
        bot_process = None
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Sunucu IP'si üzerinden 5000 portunda çalışır
    app.run(host='0.0.0.0', port=5000)
