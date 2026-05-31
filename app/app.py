import os
import socket
from flask import Flask, render_template_string
import redis

app = Flask(__name__)

# Conecta ao Redis pelo nome do serviço no Swarm
r = redis.Redis(host="redis", port=6379, decode_responses=True)

TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta http-equiv="refresh" content="3">
  <title>PedidoRápido</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@400;500&display=swap');

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: 'DM Sans', sans-serif;
      background: #0a0f1e;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      overflow: hidden;
    }

    /* Animated background grid */
    body::before {
      content: '';
      position: fixed;
      inset: 0;
      background-image:
        linear-gradient(rgba(37,99,235,0.08) 1px, transparent 1px),
        linear-gradient(90deg, rgba(37,99,235,0.08) 1px, transparent 1px);
      background-size: 48px 48px;
      animation: gridMove 20s linear infinite;
      z-index: 0;
    }

    @keyframes gridMove {
      0%   { transform: translateY(0); }
      100% { transform: translateY(48px); }
    }

    .card {
      position: relative;
      z-index: 1;
      background: linear-gradient(135deg, rgba(255,255,255,0.04), rgba(255,255,255,0.01));
      border: 1px solid rgba(37,99,235,0.3);
      border-radius: 24px;
      padding: 56px 72px;
      text-align: center;
      backdrop-filter: blur(20px);
      box-shadow:
        0 0 60px rgba(37,99,235,0.15),
        0 30px 60px rgba(0,0,0,0.5),
        inset 0 1px 0 rgba(255,255,255,0.08);
      min-width: 380px;
    }

    .logo {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 32px;
    }

    .logo-icon {
      width: 44px;
      height: 44px;
      background: linear-gradient(135deg, #2563eb, #0ea5e9);
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 22px;
    }

    h1 {
      font-family: 'Syne', sans-serif;
      font-size: 1.6rem;
      font-weight: 800;
      color: #f8fafc;
      letter-spacing: -0.5px;
    }

    .label {
      font-size: 0.78rem;
      font-weight: 500;
      letter-spacing: 3px;
      text-transform: uppercase;
      color: #475569;
      margin-bottom: 12px;
    }

    .count-wrap {
      position: relative;
      margin: 8px 0 32px;
    }

    .count {
      font-family: 'Syne', sans-serif;
      font-size: 7rem;
      font-weight: 800;
      line-height: 1;
      background: linear-gradient(135deg, #60a5fa, #0ea5e9, #38bdf8);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
      filter: drop-shadow(0 0 30px rgba(14,165,233,0.4));
    }

    .divider {
      width: 48px;
      height: 2px;
      background: linear-gradient(90deg, transparent, #2563eb, transparent);
      margin: 0 auto 24px;
    }

    .host-tag {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(16,163,74,0.1);
      border: 1px solid rgba(16,163,74,0.25);
      border-radius: 100px;
      padding: 8px 18px;
    }

    .host-dot {
      width: 8px;
      height: 8px;
      background: #22c55e;
      border-radius: 50%;
      animation: pulse 2s infinite;
    }

    @keyframes pulse {
      0%, 100% { opacity: 1; transform: scale(1); }
      50%       { opacity: 0.5; transform: scale(0.8); }
    }

    .host-label {
      font-size: 0.78rem;
      color: #64748b;
      text-transform: uppercase;
      letter-spacing: 1px;
    }

    .host-value {
      font-size: 0.82rem;
      color: #22c55e;
      font-weight: 500;
      font-family: 'DM Mono', 'Courier New', monospace;
    }

    .swarm-badge {
      margin-top: 28px;
      font-size: 0.72rem;
      color: #334155;
      letter-spacing: 1.5px;
      text-transform: uppercase;
    }

    .swarm-badge span {
      color: #2563eb;
    }
  </style>
</head>
<body>
  <div class="card">
    <div class="logo">
      <div class="logo-icon">🐳</div>
      <h1>PedidoRápido</h1>
    </div>

    <p class="label">Total de acessos</p>
    <div class="count-wrap">
      <div class="count">{{ count }}</div>
    </div>

    <div class="divider"></div>

    <div class="host-tag">
      <div class="host-dot"></div>
      <span class="host-label">Container</span>
      <span class="host-value">{{ host }}</span>
    </div>

    <p class="swarm-badge">⚙ Docker <span>Swarm</span> · Alta Disponibilidade</p>
  </div>
</body>
</html>
"""

@app.route("/")
def index():
    count = r.incr("visitas")       # incrementa atomicamente no Redis
    host  = socket.gethostname()    # hostname único de cada container
    return render_template_string(TEMPLATE, count=count, host=host)

@app.route("/health")
def health():
    try:
        r.ping()
        return {"status": "ok", "redis": "connected", "host": socket.gethostname()}, 200
    except Exception as e:
        return {"status": "error", "detail": str(e)}, 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
