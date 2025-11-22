from flask import Flask, request, jsonify, send_from_directory, make_response
from flask_cors import CORS
from datetime import datetime, timedelta
import os
import requests
import secrets

app = Flask(__name__, static_folder='.')
CORS(app, supports_credentials=True)

keys_storage = {}
verified_sessions = {}

@app.route('/setup')
def setup_guide():
    repl_url = os.environ.get('REPL_SLUG', 'workspace')
    repl_owner = os.environ.get('REPL_OWNER', 'emirzafran671')
    callback_url = f'https://{repl_url}.{repl_owner}.repl.co/verify'
    
    return f'''
        <html>
        <head>
            <title>XENO-ONTOP Setup Guide</title>
            <style>
                body {{ font-family: Arial; background: #1a1a1a; color: white; padding: 40px; }}
                .container {{ max-width: 800px; margin: 0 auto; background: rgba(20, 20, 20, 0.9); padding: 30px; border-radius: 10px; border: 2px solid #00ff41; }}
                h1 {{ color: #00ff41; }}
                code {{ background: #000; padding: 15px; display: block; margin: 10px 0; border-left: 4px solid #00ff41; word-break: break-all; font-size: 14px; }}
                .step {{ margin: 20px 0; padding: 15px; background: rgba(0, 255, 65, 0.1); border-left: 4px solid #00ff41; }}
                button {{ background: #00ff41; color: #000; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; font-weight: bold; }}
                button:hover {{ background: #00cc33; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>✓ XENO-ONTOP Setup Guide</h1>
                <p><strong>Your callback URL for Linkvertise:</strong></p>
                <code>{callback_url}</code>
                <button onclick="navigator.clipboard.writeText('{callback_url}'); alert('Copied!')">Copy URL</button>
                
                <h2 style="margin-top: 30px;">Setup Steps:</h2>
                
                <div class="step">
                    <h3>Step 1: Create Linkvertise Link</h3>
                    <p>1. Go to <a href="https://linkvertise.com" target="_blank" style="color: #00ff41;">linkvertise.com</a></p>
                    <p>2. Create a new link</p>
                    <p>3. In the "Target URL" or "Redirect URL" field, paste the callback URL above</p>
                    <p>4. Copy your Linkvertise link (the short link you'll share)</p>
                </div>
                
                <div class="step">
                    <h3>Step 2: Update script.js in Your Code</h3>
                    <p>Find line 35 in script.js:</p>
                    <code>window.open('https://link-center.net/...', '_blank');</code>
                    <p>Replace it with:</p>
                    <code>window.open('YOUR_LINKVERTISE_LINK_HERE', '_blank');</code>
                    <p>(Replace YOUR_LINKVERTISE_LINK_HERE with your actual Linkvertise link)</p>
                </div>
                
                <div class="step">
                    <h3>Step 3: Test</h3>
                    <p>1. Refresh your app</p>
                    <p>2. Click the "Linkvertise" button</p>
                    <p>3. Complete the Linkvertise task</p>
                    <p>4. You should be redirected back and verified!</p>
                </div>
                
                <p style="margin-top: 40px;"><a href="/" style="color: #00ff41; text-decoration: none;">← Back to App</a></p>
            </div>
        </body>
        </html>
    '''

@app.route('/verify')
def verify():
    try:
        hash_param = request.args.get('hash')
        
        if not hash_param:
            return '<html><body><h1>Error: No verification hash provided</h1><p>Please use the correct Linkvertise link.</p></body></html>', 400
        
        api_token = os.environ.get('LINKVERTISE_API_TOKEN')
        if not api_token:
            return '<html><body><h1>Server Error</h1><p>Linkvertise API token not configured.</p></body></html>', 500
        
        verify_url = f'https://publisher.linkvertise.com/api/v1/verify/{hash_param}'
        headers = {'Authorization': f'Bearer {api_token}'}
        
        try:
            response = requests.get(verify_url, headers=headers, timeout=10)
        except requests.Timeout:
            return f'''
                <html>
                <body style="font-family: Arial; background: #1a1a1a; color: white; text-align: center; padding: 50px;">
                    <h1 style="color: #ff4141;">Verification Timeout</h1>
                    <p>The verification service took too long to respond.</p>
                    <p>Please try again or contact support.</p>
                    <a href="/" style="color: #00ff41;">Go back to home</a>
                </body>
                </html>
            ''', 500
        except requests.RequestException as req_err:
            return f'''
                <html>
                <body style="font-family: Arial; background: #1a1a1a; color: white; text-align: center; padding: 50px;">
                    <h1 style="color: #ff4141;">Verification Error</h1>
                    <p>Unable to reach Linkvertise service.</p>
                    <p>Please try again later.</p>
                    <a href="/" style="color: #00ff41;">Go back to home</a>
                </body>
                </html>
            ''', 500
        
        if response.status_code == 200:
            session_token = secrets.token_urlsafe(32)
            verified_sessions[session_token] = {
                'verified_at': datetime.now().isoformat(),
                'expires_at': (datetime.now() + timedelta(hours=1)).isoformat()
            }
            
            resp = make_response(f'''
                <html>
                <head>
                    <title>Verification Successful</title>
                    <style>
                        body {{
                            font-family: Arial, sans-serif;
                            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%);
                            color: white;
                            display: flex;
                            justify-content: center;
                            align-items: center;
                            height: 100vh;
                            margin: 0;
                        }}
                        .container {{
                            text-align: center;
                            background: rgba(20, 20, 20, 0.9);
                            border: 2px solid #00ff41;
                            border-radius: 20px;
                            padding: 40px;
                            box-shadow: 0 0 30px rgba(0, 255, 65, 0.3);
                        }}
                        h1 {{
                            color: #00ff41;
                            text-shadow: 0 0 20px rgba(0, 255, 65, 0.8);
                        }}
                        p {{
                            font-size: 1.2rem;
                            margin: 20px 0;
                        }}
                        .btn {{
                            background: linear-gradient(135deg, #00ff41 0%, #00cc33 100%);
                            color: #000000;
                            padding: 15px 30px;
                            border: none;
                            border-radius: 10px;
                            font-size: 1.1rem;
                            font-weight: bold;
                            cursor: pointer;
                            text-decoration: none;
                            display: inline-block;
                            margin-top: 20px;
                        }}
                        .btn:hover {{
                            box-shadow: 0 6px 25px rgba(0, 255, 65, 0.5);
                        }}
                    </style>
                </head>
                <body>
                    <div class="container">
                        <h1>✓ Verification Successful!</h1>
                        <p>You have successfully completed the Linkvertise task.</p>
                        <p>You can now generate your FREE key!</p>
                        <a href="/" class="btn">Go to Key Generator</a>
                    </div>
                </body>
                </html>
            ''')
            resp.set_cookie('session_token', session_token, max_age=3600, httponly=True, samesite='Lax')
            return resp
        else:
            return f'''
                <html>
                <body style="font-family: Arial; background: #1a1a1a; color: white; text-align: center; padding: 50px;">
                    <h1 style="color: #ff4141;">Verification Failed</h1>
                    <p>The verification hash is invalid or has already been used.</p>
                    <p>Please try again with a fresh Linkvertise link.</p>
                    <a href="/" style="color: #00ff41;">Go back to home</a>
                </body>
                </html>
            ''', 400
            
    except Exception as e:
        return f'<html><body><h1>Error</h1><p>{str(e)}</p></body></html>', 500

@app.route('/checkVerification', methods=['GET'])
def check_verification():
    try:
        session_token = request.cookies.get('session_token')
        
        if not session_token or session_token not in verified_sessions:
            return jsonify({'verified': False}), 200
        
        session_data = verified_sessions[session_token]
        expires_at = datetime.fromisoformat(session_data['expires_at'])
        
        if datetime.now() > expires_at:
            del verified_sessions[session_token]
            return jsonify({'verified': False, 'message': 'Session expired'}), 200
        
        return jsonify({
            'verified': True,
            'verified_at': session_data['verified_at'],
            'expires_at': session_data['expires_at']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e), 'verified': False}), 500

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('.', path)

@app.route('/saveKey', methods=['POST'])
def save_key():
    try:
        data = request.json
        key = data.get('key')
        
        if not key:
            return jsonify({'error': 'No key provided'}), 400
        
        expiry_time = datetime.now() + timedelta(hours=5)
        
        keys_storage[key] = {
            'created_at': datetime.now().isoformat(),
            'expires_at': expiry_time.isoformat(),
            'is_active': True
        }
        
        return jsonify({
            'success': True,
            'key': key,
            'expires_at': expiry_time.isoformat(),
            'message': 'Key saved successfully'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/validate', methods=['POST'])
def validate_key():
    try:
        data = request.json
        key = data.get('key')
        
        if not key:
            return jsonify({'error': 'No key provided'}), 400
        
        if key not in keys_storage:
            return jsonify({
                'valid': False,
                'message': 'Key not found'
            }), 200
        
        key_data = keys_storage[key]
        expiry_time = datetime.fromisoformat(key_data['expires_at'])
        current_time = datetime.now()
        
        if current_time > expiry_time:
            keys_storage[key]['is_active'] = False
            return jsonify({
                'valid': False,
                'message': 'Key has expired',
                'expired_at': key_data['expires_at']
            }), 200
        
        time_remaining = expiry_time - current_time
        hours_remaining = time_remaining.total_seconds() / 3600
        
        return jsonify({
            'valid': True,
            'message': 'Key is valid',
            'created_at': key_data['created_at'],
            'expires_at': key_data['expires_at'],
            'hours_remaining': round(hours_remaining, 2)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/keys', methods=['GET'])
def list_keys():
    return jsonify({
        'total_keys': len(keys_storage),
        'keys': keys_storage
    }), 200

@app.route('/roblox-example')
def roblox_example():
    return '''
    <html>
    <head>
        <title>XENO-ONTOP Roblox Integration</title>
        <style>
            body { font-family: 'Courier New', monospace; background: #1a1a1a; color: white; padding: 20px; }
            .container { max-width: 1000px; margin: 0 auto; }
            h1 { color: #00ff41; }
            h2 { color: #00ff41; margin-top: 30px; }
            code { background: #000; padding: 15px; display: block; margin: 15px 0; border-left: 4px solid #00ff41; overflow-x: auto; font-size: 12px; }
            .section { background: rgba(0, 255, 65, 0.1); padding: 20px; margin: 20px 0; border-left: 4px solid #00ff41; }
            a { color: #00ff41; text-decoration: none; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>✓ XENO-ONTOP Roblox Integration Guide</h1>
            
            <div class="section">
                <h2>1. API Endpoint</h2>
                <p>Your validation endpoint:</p>
                <code>POST /validate</code>
                <p>Base URL (once published): <code>https://your-app-url.replit.app</code></p>
            </div>
            
            <div class="section">
                <h2>2. Roblox Script Example</h2>
                <p>Add this to your Roblox game script (ServerScriptService or any server script):</p>
                <code>local HttpService = game:GetService("HttpService")
local API_URL = "https://your-app-url.replit.app"

function validateKey(key)
    local success, response = pcall(function()
        return HttpService:PostAsync(
            API_URL .. "/validate",
            HttpService:JSONEncode({key = key}),
            Enum.HttpContentType.ApplicationJson
        )
    end)
    
    if success then
        local data = HttpService:JSONDecode(response)
        return data.valid, data
    else
        return false, {error = response}
    end
end

-- Usage Example:
local playerKey = "XENO-ONTOP-A1B2-FREE"
local isValid, keyData = validateKey(playerKey)

if isValid then
    print("✓ Key is valid! Hours remaining: " .. keyData.hours_remaining)
    -- Grant access or reward here
else
    print("✗ Invalid key: " .. keyData.message)
    -- Deny access
end</code>
            </div>
            
            <div class="section">
                <h2>3. Response Format</h2>
                <p><strong>Valid Key:</strong></p>
                <code>{
  "valid": true,
  "message": "Key is valid",
  "created_at": "2025-11-22T10:30:00.000000",
  "expires_at": "2025-11-22T15:30:00.000000",
  "hours_remaining": 4.5
}</code>
                
                <p><strong>Invalid Key:</strong></p>
                <code>{
  "valid": false,
  "message": "Key not found"
}</code>
                
                <p><strong>Expired Key:</strong></p>
                <code>{
  "valid": false,
  "message": "Key has expired",
  "expired_at": "2025-11-22T15:30:00.000000"
}</code>
            </div>
            
            <div class="section">
                <h2>4. Setup Instructions</h2>
                <ol>
                    <li><a href="/">Generate a test key on the main app</a></li>
                    <li>Copy the key and save it somewhere</li>
                    <li><strong>Publish your Replit app</strong> (click Publish in your Replit workspace)</li>
                    <li>Replace "https://your-app-url.replit.app" in the script with your actual published URL</li>
                    <li>Add the script to your Roblox game</li>
                    <li>Test by having players enter keys in your game</li>
                </ol>
            </div>
            
            <div class="section">
                <h2>5. Testing Without Publishing</h2>
                <p>During development, you can test with:</p>
                <code>local API_URL = "http://localhost:5000"</code>
                <p>This only works if you're testing locally. Once deployed, use your published Replit URL.</p>
            </div>
            
            <p style="margin-top: 40px;"><a href="/">← Back to App</a></p>
        </div>
    </body>
    </html>
    '''

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
