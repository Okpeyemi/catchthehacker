import os
import json
from flask import Flask, send_file, request, jsonify
from datetime import datetime
import requests as http_requests
from hashlib import sha256

app = Flask(__name__)

# Clé secrète pour accéder aux logs (change-la !)
LOG_SECRET = os.environ.get('LOG_SECRET', 'change_me_in_production')

@app.route('/rectangle.png')
def serve_image():
    # Récupère l'IP
    ip = request.headers.get('X-Forwarded-For', request.remote_addr)
    if ',' in ip:
        ip = ip.split(',')[0].strip()

    # Géolocalisation via API gratuite
    try:
        geo_response = http_requests.get(f'http://ip-api.com/json/{ip}', timeout=5)
        geo_data = geo_response.json()
    except Exception:
        geo_data = {}

    # Log complet enrichi
    log_data = {
        'timestamp': datetime.now().isoformat(),
        'ip': ip,

        # --- Identité navigateur ---
        'user_agent': request.headers.get('User-Agent'),
        'referer': request.headers.get('Referer', 'Direct access'),
        'accept_language': request.headers.get('Accept-Language'),

        # --- Client Hints (navigateurs modernes) ---
        'platform': request.headers.get('Sec-CH-UA-Platform'),
        'mobile': request.headers.get('Sec-CH-UA-Mobile'),
        'browser_hint': request.headers.get('Sec-CH-UA'),

        # --- Réseau ---
        'connection': request.headers.get('Connection'),
        'cache_control': request.headers.get('Cache-Control'),
        'dnt': request.headers.get('DNT'),  # Do Not Track

        # --- Géolocalisation ---
        'location': {
            'country': geo_data.get('country'),
            'country_code': geo_data.get('countryCode'),
            'region': geo_data.get('regionName'),
            'city': geo_data.get('city'),
            'zip': geo_data.get('zip'),
            'lat': geo_data.get('lat'),
            'lon': geo_data.get('lon'),
            'timezone': geo_data.get('timezone'),
            'isp': geo_data.get('isp'),
            'org': geo_data.get('org'),
            'as': geo_data.get('as'),
        }
    }

    # Affiche dans la console
    print(json.dumps(log_data, indent=2))

    # Sauvegarde dans un fichier
    with open('access.log', 'a') as f:
        f.write(json.dumps(log_data) + '\n')

    # Retourne l'image
    return send_file('rectangle.png', mimetype='image/png')


# =============================================
# ENDPOINT POUR CONSULTER LES LOGS À DISTANCE
# =============================================

@app.route('/logs')
def view_logs():
    # Vérification de la clé secrète
    key = request.args.get('key', '')
    if key != LOG_SECRET:
        return jsonify({'error': 'Unauthorized'}), 401

    # Paramètres optionnels
    limit = request.args.get('limit', 50, type=int)  # Nombre de logs
    ip_filter = request.args.get('ip')                # Filtrer par IP

    try:
        with open('access.log', 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        return jsonify({'message': 'Aucun log pour le moment', 'logs': []})

    # Parse les logs
    logs = []
    for line in lines:
        try:
            entry = json.loads(line.strip())
            if ip_filter and entry.get('ip') != ip_filter:
                continue
            logs.append(entry)
        except json.JSONDecodeError:
            continue

    # Les plus récents en premier, avec limite
    logs = logs[-limit:][::-1]

    return jsonify({
        'total': len(logs),
        'logs': logs
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000)