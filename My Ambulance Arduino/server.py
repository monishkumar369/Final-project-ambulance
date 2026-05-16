from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)

traffic_state = "red"
emergency_active = False

@app.route('/api/signal', methods=['POST'])
def update_signal():
    global traffic_state, emergency_active
    data = request.json
    
    traffic_state = data.get('state', 'red')
    emergency_active = (traffic_state == 'green')
    
    print(f"[{datetime.now()}] Signal changed to {traffic_state.upper()}")
    return jsonify({
        "status": "success",
        "state": traffic_state,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/signal', methods=['GET'])
def get_signal():
    return jsonify({
        "state": traffic_state,
        "emergency": emergency_active,
        "last_update": datetime.now().isoformat()
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)
