# aux_service/app.py
from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route('/notify', methods=['POST'])
def notify():
    """Simula el envío de una notificación."""
    try:
        data = request.json
        message = data.get('message')
        print(f"--- Notificación Recibida ---")
        print(f"Mensaje: {message}")
        print(f"-----------------------------")
        return jsonify({'message': 'Notificación procesada'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(port=5003, debug=True)