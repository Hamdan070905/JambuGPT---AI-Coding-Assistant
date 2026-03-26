#!/usr/bin/env python3
"""
Simple JambuGPT Chatbot - No external dependencies required
This is a basic version that works without Flask or OpenAI
"""

import json
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import os

class ChatHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(self.get_html().encode())
        elif self.path == '/api/history':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(self.get_chat_history()).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        if self.path == '/api/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            # Simple AI response simulation
            response = self.generate_simple_response(data.get('message', ''))
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response_data = {
                'response': response,
                'timestamp': time.time()
            }
            self.wfile.write(json.dumps(response_data).encode())
        elif self.path == '/api/clear':
            self.chat_history = []
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'message': 'Chat history cleared'}).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def generate_simple_response(self, message):
        """Simple response generator - replace with actual AI integration"""
        message_lower = message.lower()
        
        if 'hello' in message_lower or 'hi' in message_lower:
            return "Hello! I'm JambuGPT, your AI assistant. How can I help you today?"
        elif 'help' in message_lower:
            return "I can help you with various tasks! Try asking me about:\n- Programming and coding\n- General knowledge questions\n- Problem solving\n- Creative writing\n- And much more!"
        elif 'code' in message_lower or 'programming' in message_lower:
            return "I'd be happy to help with programming! What language or framework are you working with? I can assist with code examples, debugging, and best practices."
        elif 'weather' in message_lower:
            return "I don't have access to real-time weather data, but I can help you find weather information or discuss climate topics!"
        elif 'thank' in message_lower:
            return "You're very welcome! I'm here to help whenever you need assistance."
        else:
            return f"I understand you're asking about: '{message}'. This is a demo response. To get real AI responses, you'll need to:\n\n1. Install Flask and OpenAI: `pip install flask openai`\n2. Get an OpenAI API key\n3. Update the app.py file with your API key\n\nFor now, I'm simulating responses. What else would you like to know?"
    
    def get_chat_history(self):
        return getattr(self, 'chat_history', [])
    
    def get_html(self):
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JambuGPT - Simple Demo</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .chat-container {
            width: 90%;
            max-width: 800px;
            height: 80vh;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 1rem 2rem;
            text-align: center;
        }
        .header h1 {
            font-size: 1.8rem;
            margin-bottom: 0.5rem;
        }
        .header p {
            opacity: 0.9;
            font-size: 0.9rem;
        }
        .messages {
            flex: 1;
            padding: 1rem;
            overflow-y: auto;
            background: #f8fafc;
        }
        .message {
            margin-bottom: 1rem;
            display: flex;
            gap: 0.75rem;
        }
        .user-message {
            flex-direction: row-reverse;
        }
        .message-avatar {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
        }
        .user-avatar {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .assistant-avatar {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        .message-content {
            flex: 1;
            max-width: 70%;
        }
        .message-text {
            background: white;
            padding: 1rem;
            border-radius: 18px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
            line-height: 1.5;
        }
        .user-message .message-text {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .input-area {
            padding: 1rem 2rem;
            background: white;
            border-top: 1px solid #e2e8f0;
        }
        .input-wrapper {
            display: flex;
            gap: 0.75rem;
            background: #f8fafc;
            border: 2px solid #e2e8f0;
            border-radius: 25px;
            padding: 0.75rem 1rem;
        }
        .input-wrapper:focus-within {
            border-color: #667eea;
        }
        #messageInput {
            flex: 1;
            border: none;
            background: none;
            outline: none;
            font-size: 1rem;
            padding: 0.5rem;
        }
        .send-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border: none;
            color: white;
            padding: 0.75rem 1.5rem;
            border-radius: 20px;
            cursor: pointer;
            font-weight: 500;
        }
        .send-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }
        .welcome {
            text-align: center;
            padding: 2rem;
            color: #64748b;
        }
        .welcome h2 {
            color: #1e293b;
            margin-bottom: 1rem;
        }
        .demo-notice {
            background: #fef3c7;
            border: 1px solid #f59e0b;
            border-radius: 8px;
            padding: 1rem;
            margin: 1rem 0;
            color: #92400e;
        }
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="header">
            <h1>🤖 JambuGPT</h1>
            <p>Simple Demo Version - No Dependencies Required</p>
        </div>
        
        <div class="messages" id="messages">
            <div class="welcome">
                <h2>Welcome to JambuGPT!</h2>
                <p>This is a simple demo version that works without external dependencies.</p>
                <div class="demo-notice">
                    <strong>Demo Mode:</strong> This version uses simple response patterns. 
                    For full AI capabilities, install Flask and OpenAI dependencies.
                </div>
                <p>Try asking me anything!</p>
            </div>
        </div>
        
        <div class="input-area">
            <div class="input-wrapper">
                <input type="text" id="messageInput" placeholder="Type your message here...">
                <button class="send-btn" onclick="sendMessage()">Send</button>
            </div>
        </div>
    </div>

    <script>
        const messagesContainer = document.getElementById('messages');
        const messageInput = document.getElementById('messageInput');
        
        messageInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
        
        function addMessage(sender, content) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${sender}-message`;
            
            const avatar = document.createElement('div');
            avatar.className = `message-avatar ${sender}-avatar`;
            avatar.textContent = sender === 'user' ? 'U' : 'J';
            
            const messageContent = document.createElement('div');
            messageContent.className = 'message-content';
            
            const messageText = document.createElement('div');
            messageText.className = 'message-text';
            messageText.textContent = content;
            
            messageContent.appendChild(messageText);
            messageDiv.appendChild(avatar);
            messageDiv.appendChild(messageContent);
            
            messagesContainer.appendChild(messageDiv);
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }
        
        async function sendMessage() {
            const message = messageInput.value.trim();
            if (!message) return;
            
            addMessage('user', message);
            messageInput.value = '';
            
            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ message: message })
                });
                
                const data = await response.json();
                addMessage('assistant', data.response);
            } catch (error) {
                addMessage('assistant', 'Sorry, there was an error processing your message.');
            }
        }
    </script>
</body>
</html>
        """

if __name__ == '__main__':
    server = HTTPServer(('localhost', 5000), ChatHandler)
    print("🚀 JambuGPT Simple Demo Server Starting...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("⚠️  This is a demo version - no external dependencies required!")
    print("🔧 To get full AI features, install: pip install flask openai")
    print("Press Ctrl+C to stop the server")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Server stopped. Goodbye!")
        server.shutdown()

