# api_gateway/app.py
import requests
from flask import Flask, jsonify, request, render_template_string
import os

app = Flask(__name__)

# URLs de los microservicios leídas desde variables de entorno
SERVICES = {
    'users': os.getenv('USERS_SERVICE_URL'),
    'data': os.getenv('DATA_SERVICE_URL'),
    'aux': os.getenv('AUX_SERVICE_URL'),
}

# Puerto del API Gateway leído desde variables de entorno, con un valor por defecto
API_GATEWAY_PORT = int(os.getenv('API_GATEWAY_PORT', 5000))

# HTML para la interfaz de usuario.
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>API Gateway - Microservicios</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap');
        
        body {
            font-family: 'Inter', sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #1a1a2e;
            color: #e0e0e0;
            display: flex;
            justify-content: center;
            align-items: flex-start;
            min-height: 100vh;
        }
        .container {
            width: 100%;
            max-width: 900px;
            margin-top: 20px;
            background: #2a2a44;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
        }
        h1, h2 {
            color: #8be9fd;
            text-align: center;
            font-weight: 600;
        }
        h2 {
            border-bottom: 2px solid #4a4a6e;
            padding-bottom: 10px;
        }
        .status-section {
            background-color: #3e3e60;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 25px;
            text-align: center;
        }
        .status-item {
            display: inline-flex;
            align-items: center;
            margin: 0 15px;
            font-size: 1.1em;
        }
        .status-light {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 8px;
        }
        .status-light.online { background-color: #50fa7b; }
        .status-light.offline { background-color: #ff5555; }
        .form-section {
            background-color: #3e3e60;
            padding: 25px;
            border-radius: 8px;
            margin-bottom: 25px;
        }
        label, input, button, textarea {
            width: 100%;
            margin-bottom: 15px;
            border-radius: 6px;
            font-family: 'Inter', sans-serif;
        }
        input[type="text"], input[type="email"], textarea {
            background-color: #2a2a44;
            border: 1px solid #4a4a6e;
            color: #f8f8f2;
            padding: 12px;
        }
        button {
            background-color: #bd93f9;
            color: #2a2a44;
            border: none;
            padding: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: background-color 0.3s ease, transform 0.1s ease;
        }
        button:hover {
            background-color: #ff79c6;
            transform: translateY(-2px);
        }
        .response-box {
            background-color: #2a2a44;
            border: 1px solid #4a4a6e;
            padding: 15px;
            border-radius: 8px;
            white-space: pre-wrap;
            word-wrap: break-word;
            margin-top: 15px;
            min-height: 50px;
        }
        .message-success { color: #50fa7b; }
        .message-error { color: #ff5555; }
        .message-info { color: #8be9fd; }
    </style>
</head>
<body>
    <div class="container">
        <h1>API Gateway 🚀</h1>
        <div class="status-section">
            <h2>Estado de los Servicios</h2>
            <div id="serviceStatus">
                <!-- Status will be populated by JavaScript -->
            </div>
        </div>
        
        <div class="form-section">
            <h2>1. Crear Nuevo Usuario</h2>
            <form id="createUserForm">
                <label for="username">Nombre de usuario:</label>
                <input type="text" id="username" name="username" required>
                <label for="email">Email:</label>
                <input type="email" id="email" name="email" required>
                <button type="submit">Crear Usuario</button>
            </form>
            <div class="response-box" id="createUserResponse"></div>
        </div>

        <div class="form-section">
            <h2>2. Crear Entrada de Datos</h2>
            <form id="createDataForm">
                <label for="userId">ID de Usuario:</label>
                <input type="text" id="userId" name="userId" required>
                <label for="content">Contenido:</label>
                <textarea id="content" name="content" rows="4" required></textarea>
                <button type="submit">Crear Entrada</button>
            </form>
            <div class="response-box" id="createDataResponse"></div>
        </div>

        <div class="form-section">
            <h2>3. Ver Usuarios</h2>
            <button id="getUsersBtn">Obtener Todos los Usuarios</button>
            <div class="response-box" id="getUsersResponse"></div>
        </div>
    </div>

    <script>
        // URLs de los microservicios
        const SERVICES = {
            'users': 'http://127.0.0.1:5001',
            'data': 'http://127.0.0.1:5002',
            'aux': 'http://127.0.0.1:5003',
        };

        async function checkServiceStatus() {
            const statusDiv = document.getElementById('serviceStatus');
            statusDiv.innerHTML = ''; // Clear previous status
            for (const service in SERVICES) {
                const url = SERVICES[service];
                const statusItem = document.createElement('div');
                statusItem.className = 'status-item';
                const statusLight = document.createElement('span');
                statusLight.className = 'status-light';
                const statusText = document.createElement('span');

                try {
                    // Try to connect to the service.
                    const response = await fetch(url, { method: 'GET' });
                    if (response.ok) {
                        statusLight.classList.add('online');
                        statusText.textContent = `${service.charAt(0).toUpperCase() + service.slice(1)}: Online ✅`;
                    } else {
                        statusLight.classList.add('offline');
                        statusText.textContent = `${service.charAt(0).toUpperCase() + service.slice(1)}: Offline ❌`;
                    }
                } catch (error) {
                    statusLight.classList.add('offline');
                    statusText.textContent = `${service.charAt(0).toUpperCase() + service.slice(1)}: Offline ❌`;
                }
                statusItem.appendChild(statusLight);
                statusItem.appendChild(statusText);
                statusDiv.appendChild(statusItem);
            }
        }

        document.addEventListener('DOMContentLoaded', checkServiceStatus);
        
        document.getElementById('createUserForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('username').value;
            const email = document.getElementById('email').value;
            const responseBox = document.getElementById('createUserResponse');
            
            responseBox.textContent = 'Creando usuario...';
            responseBox.className = 'response-box message-info';

            try {
                const response = await fetch('/users', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username, email })
                });
                const result = await response.json();
                responseBox.textContent = JSON.stringify(result, null, 2);
                if (response.ok) {
                    responseBox.className = 'response-box message-success';
                } else {
                    responseBox.className = 'response-box message-error';
                }
            } catch (error) {
                responseBox.textContent = 'Error: No se pudo conectar con el API Gateway.';
                responseBox.className = 'response-box message-error';
            }
        });

        document.getElementById('createDataForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const userId = parseInt(document.getElementById('userId').value);
            const content = document.getElementById('content').value;
            const responseBox = document.getElementById('createDataResponse');
            
            responseBox.textContent = 'Creando entrada de datos...';
            responseBox.className = 'response-box message-info';

            try {
                const response = await fetch('/data', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ user_id: userId, content })
                });
                const result = await response.json();
                responseBox.textContent = JSON.stringify(result, null, 2);
                if (response.ok) {
                    responseBox.className = 'response-box message-success';
                } else {
                    responseBox.className = 'response-box message-error';
                }
            } catch (error) {
                responseBox.textContent = 'Error: No se pudo conectar con el API Gateway.';
                responseBox.className = 'response-box message-error';
            }
        });

        document.getElementById('getUsersBtn').addEventListener('click', async () => {
            const responseBox = document.getElementById('getUsersResponse');
            
            responseBox.textContent = 'Obteniendo usuarios...';
            responseBox.className = 'response-box message-info';
            
            try {
                const response = await fetch('/users');
                const result = await response.json();
                responseBox.textContent = JSON.stringify(result, null, 2);
                if (response.ok) {
                    responseBox.className = 'response-box message-success';
                } else {
                    responseBox.className = 'response-box message-error';
                }
            } catch (error) {
                responseBox.textContent = 'Error: No se pudo conectar con el API Gateway.';
                responseBox.className = 'response-box message-error';
            }
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Sirve la página principal con la interfaz de usuario."""
    return render_template_string(HTML_TEMPLATE)

@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def gateway(path):
    """
    Punto de entrada principal que redirige las peticiones a los microservicios correctos.
    """
    service = None
    if path.startswith('users'):
        service = 'users'
    elif path.startswith('data'):
        service = 'data'
    elif path.startswith('aux'):
        service = 'aux'
    else:
        return jsonify({'error': 'Ruta no encontrada'}), 404

    target_url = f"{SERVICES[service]}/{path}"
    
    try:
        if request.method == 'GET':
            resp = requests.get(target_url, params=request.args)
        elif request.method == 'POST':
            resp = requests.post(target_url, json=request.json)
        elif request.method == 'PUT':
            resp = requests.put(target_url, json=request.json)
        elif request.method == 'DELETE':
            resp = requests.delete(target_url)
        
        return jsonify(resp.json()), resp.status_code

    except requests.exceptions.RequestException as e:
        return jsonify({'error': 'Error de conexión con el microservicio', 'details': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=API_GATEWAY_PORT, debug=True)
