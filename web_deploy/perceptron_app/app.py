import os
import json
from flask import Flask, render_template, request, jsonify
import pickle
import numpy as np

from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

# Načtení natrénovaného modelu
try:
    with open('data/model.pkl', 'rb') as f:
        saved_data = pickle.load(f)
        p = saved_data['perceptron']
        vectorizer = saved_data['vectorizer']
        stats = saved_data['stats']
        
        vocab = vectorizer.vocabulary_
        words = [""] * len(vocab)
        for word, index in vocab.items():
            words[index] = word
            
        weights = p.w
        word_weights = list(zip(words, weights))
        word_weights_sorted = sorted(word_weights, key=lambda x: x[1], reverse=True)
        
        top_positive = [{"word": w, "weight": round(wt, 4)} for w, wt in word_weights_sorted[:10]]
        top_negative = [{"word": w, "weight": round(wt, 4)} for w, wt in word_weights_sorted[-10:]]

except Exception as e:
    print(f"Chyba při načítání modelu: {e}")
    p = None

# Historie testování
prediction_history = []
SAVED_FILE = 'data/saved_evaluations.json'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stats', methods=['GET'])
def get_stats():
    if not p:
        return jsonify({"error": "Model nenalezen. Spusťte main.py."}), 404
        
    return jsonify({
        "stats": stats,
        "history": p.history,
        "top_positive": top_positive,
        "top_negative": top_negative
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    if not p:
        return jsonify({"error": "Model není načten."}), 500
        
    data = request.json
    text = data.get("text", "").strip()
    
    if not text:
        return jsonify({"error": "Prázdný text."}), 400
        
    x_custom = vectorizer.transform([text])
    x_vec = x_custom.toarray()[0]
    
    word_contributions = []
    analyzer = vectorizer.build_analyzer()
    tokens = analyzer(text)
    
    y_in = p.b
    for token in tokens:
        if token in vectorizer.vocabulary_:
            idx = vectorizer.vocabulary_[token]
            weight = p.w[idx]
            y_in += weight
            word_contributions.append({"word": token, "weight": round(weight, 4)})
            
    pred = p.predict(x_vec)
    
    if pred == 1:
        sentiment = "Pozitivní"
    elif pred == -1:
        sentiment = "Negativní"
    else:
        sentiment = "Neutrální"
        
    result = {
        "text": text,
        "sentiment": sentiment,
        "raw_score": round(y_in, 4),
        "threshold": p.theta,
        "contributions": word_contributions
    }
    
    prediction_history.insert(0, result)
    if len(prediction_history) > 5:
        prediction_history.pop()
        
    return jsonify(result)

@app.route('/api/history', methods=['GET'])
def get_history():
    return jsonify(prediction_history)

@app.route('/api/saved', methods=['GET'])
def get_saved():
    if not os.path.exists(SAVED_FILE):
        return jsonify([])
    try:
        with open(SAVED_FILE, 'r', encoding='utf-8') as f:
            return jsonify(json.load(f))
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/save', methods=['POST'])
def save_evaluation():
    data = request.json
    if not data or 'text' not in data:
        return jsonify({"error": "Neplatná data."}), 400
        
    saved_list = []
    if os.path.exists(SAVED_FILE):
        try:
            with open(SAVED_FILE, 'r', encoding='utf-8') as f:
                saved_list = json.load(f)
        except:
            saved_list = []
            
    saved_list.insert(0, data)
    
    try:
        with open(SAVED_FILE, 'w', encoding='utf-8') as f:
            json.dump(saved_list, f, ensure_ascii=False, indent=4)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
