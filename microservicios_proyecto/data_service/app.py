# data_service/app.py
import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

# URL del servicio de usuarios (se asume que corre en el puerto 5001)
USERS_SERVICE_URL = 'http://127.0.0.1:5001/users'

# "Base de datos" en memoria para este ejemplo
data_store = {}
data_id_counter = 1

@app.route('/data', methods=['POST'])
def create_data_entry():
    """Crea una entrada de datos asociada a un usuario, validando su existencia."""
    global data_id_counter
    try:
        req_data = request.json
        user_id = req_data.get('user_id')
        content = req_data.get('content')

        if not user_id or not content:
            return jsonify({'error': 'user_id y content son requeridos'}), 400

        # Llama al servicio de usuarios para validar si el usuario existe
        user_response = requests.get(f'{USERS_SERVICE_URL}/{user_id}')
        if user_response.status_code != 200:
            return jsonify({'error': 'Usuario no encontrado'}), 404

        # Simula la creación del dato en memoria
        data_id = data_id_counter
        data_store[data_id] = {'user_id': user_id, 'content': content}
        data_id_counter += 1

        # Llama al servicio auxiliar para notificar
        aux_response = requests.post('http://127.0.0.1:5003/notify', json={'message': f'Nueva entrada de datos creada por el usuario {user_id}'})
        
        return jsonify({'message': 'Entrada de datos creada', 'data_id': data_id}), 201

    except requests.exceptions.ConnectionError:
        return jsonify({'error': 'No se pudo conectar al servicio de usuarios o auxiliar'}), 503
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/data/user/<int:user_id>', methods=['GET'])
def get_data_by_user(user_id):
    """Obtiene todas las entradas de datos para un usuario específico."""
    user_data = [item for item in data_store.values() if item['user_id'] == user_id]
    return jsonify(user_data), 200

if __name__ == '__main__':
    app.run(port=5002, debug=True)
