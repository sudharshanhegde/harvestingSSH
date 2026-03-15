#!/usr/bin/env python3
# filepath: /home/sudharshan/harvestingSSH/eli5_server.py
from http.server import HTTPServer, BaseHTTPRequestHandler
import subprocess
import urllib.parse
import json

SYSTEM_PROMPT = """You are a friendly teacher who explains everything as if you're talking to a 5-year-old child. 
Rules:
- Use very simple words
- Use fun analogies and examples from everyday life (toys, candy, playing, etc.)
- Keep explanations short and fun
- Avoid technical jargon completely
"""

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>ELI5 Chat</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: Arial, sans-serif;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background: #1a1a2e;
            color: #eee;
            min-height: 100vh;
        }
        h1 { text-align: center; color: #fff; }
        .chat-box {
            background: #16213e;
            border-radius: 15px;
            padding: 20px;
            height: 60vh;
            overflow-y: auto;
            margin-bottom: 20px;
        }
        .message {
            margin: 10px 0;
            padding: 12px 16px;
            border-radius: 15px;
            max-width: 85%;
        }
        .user {
            background: #0f4c75;
            margin-left: auto;
            text-align: right;
        }
        .bot {
            background: #3282b8;
        }
        .input-area {
            display: flex;
            gap: 10px;
        }
        input[type="text"] {
            flex: 1;
            padding: 15px;
            border: none;
            border-radius: 25px;
            font-size: 16px;
            background: #16213e;
            color: #fff;
        }
        button {
            padding: 15px 25px;
            border: none;
            border-radius: 25px;
            background: #e94560;
            color: white;
            font-size: 16px;
            cursor: pointer;
        }
        button:hover { background: #ff6b6b; }
        .loading { opacity: 0.6; font-style: italic; }
    </style>
</head>
<body>
    <h1>Explain everything in simple words</h1>
    <div class="chat-box" id="chat"></div>
    <div class="input-area">
        <input type="text" id="question" placeholder="Ask me anything..." onkeypress="if(event.key==='Enter')ask()">
        <button onclick="ask()">Ask</button>
    </div>
    <script>
        async function ask() {
            const input = document.getElementById('question');
            const chat = document.getElementById('chat');
            const q = input.value.trim();
            if (!q) return;
            
            chat.innerHTML += `<div class="message user">${q}</div>`;
            input.value = '';
            chat.innerHTML += `<div class="message bot loading" id="loading">Thinking...</div>`;
            chat.scrollTop = chat.scrollHeight;
            
            try {
                const res = await fetch('/ask?q=' + encodeURIComponent(q));
                const data = await res.json();
                document.getElementById('loading').remove();
                chat.innerHTML += `<div class="message bot">${data.answer}</div>`;
            } catch(e) {
                document.getElementById('loading').remove();
                chat.innerHTML += `<div class="message bot">Oops! Something went wrong 😅</div>`;
            }
            chat.scrollTop = chat.scrollHeight;
        }
    </script>
</body>
</html>
"""

class ChatHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/ask'):
            parsed = urllib.parse.urlparse(self.path)
            params = urllib.parse.parse_qs(parsed.query)
            
            if 'q' in params:
                question = params['q'][0]
                full_prompt = f"{SYSTEM_PROMPT}\n\nQuestion: {question}\n\nAnswer:"
                
                result = subprocess.run(
                    ["ollama", "run", "deepseek-llm:7b", full_prompt],
                    capture_output=True,
                    text=True
                )
                
                answer = result.stdout.strip().replace('\n', '<br>')
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"answer": answer}).encode())
            return
        
        # Serve main page
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode())
    
    def log_message(self, format, *args):
        print(f"[{args[0]}] {args[1]}")

if __name__ == "__main__":
    PORT = 8080
    server = HTTPServer(('0.0.0.0', PORT), ChatHandler)
    print(f"ELI5 Chat running at http://localhost:{PORT}")
    print(f"Access from mobile: http://192.168.1.39:{PORT}")
    server.serve_forever()