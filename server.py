#!/usr/bin/env python3
"""
WP Bulk Publisher — License Server
Deploy karo: Railway / Render / VPS pe
Admin panel: /admin se keys banao
"""

from flask import Flask, request, jsonify, render_template_string
import json, os, hashlib, secrets, string
from datetime import datetime

app = Flask(__name__)

# ─── DATA FILE ───────────────────────────────
DATA_FILE   = "licenses.json"
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "change-this-secret-admin-token")

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"licenses": {}}
    with open(DATA_FILE) as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# ─── KEY GENERATOR ───────────────────────────
def generate_key():
    """XXXX-XXXX-XXXX-XXXX format key banao"""
    chars = string.ascii_uppercase + string.digits
    parts = [''.join(secrets.choice(chars) for _ in range(4)) for _ in range(4)]
    return '-'.join(parts)

# ─── API ROUTES ──────────────────────────────

@app.route('/verify', methods=['POST'])
def verify_license():
    """App yahan se license verify karta hai"""
    body    = request.get_json()
    key     = (body.get('key') or '').strip().upper()
    hw_id   = (body.get('hw_id') or '').strip()

    if not key or not hw_id:
        return jsonify({"valid": False, "message": "Key aur HW ID zaroori hai"}), 400

    data = load_data()
    lic  = data["licenses"].get(key)

    if not lic:
        return jsonify({"valid": False, "message": "License key galat hai"}), 200

    if lic["status"] == "revoked":
        return jsonify({"valid": False, "message": "License revoke ho gayi hai"}), 200

    # Pehli baar activate
    if not lic.get("hw_id"):
        lic["hw_id"]        = hw_id
        lic["activated_at"] = datetime.now().isoformat()
        lic["status"]       = "active"
        save_data(data)
        return jsonify({
            "valid":   True,
            "message": "License activate ho gayi! Welcome 🎉",
            "plan":    lic.get("plan", "standard"),
        }), 200

    # Same machine check
    if lic["hw_id"] == hw_id:
        return jsonify({
            "valid":   True,
            "message": "License valid hai ✅",
            "plan":    lic.get("plan", "standard"),
        }), 200

    # Different machine
    return jsonify({
        "valid":   False,
        "message": "Yeh license doosre PC pe activate hai. Contact karo support@yoursite.com",
    }), 200


@app.route('/admin/keys', methods=['GET'])
def admin_keys():
    """Sari keys list karo — admin token required"""
    token = request.headers.get("X-Admin-Token") or request.args.get("token")
    if token != ADMIN_TOKEN:
        return jsonify({"error": "Unauthorized"}), 401
    data = load_data()
    return jsonify(data["licenses"]), 200


@app.route('/admin/generate', methods=['POST'])
def admin_generate():
    """Nayi key generate karo"""
    token = request.headers.get("X-Admin-Token") or request.args.get("token")
    if token != ADMIN_TOKEN:
        return jsonify({"error": "Unauthorized"}), 401

    body  = request.get_json() or {}
    plan  = body.get("plan", "standard")
    note  = body.get("note", "")
    key   = generate_key()
    data  = load_data()

    data["licenses"][key] = {
        "status":     "unused",
        "plan":       plan,
        "note":       note,
        "hw_id":      None,
        "created_at": datetime.now().isoformat(),
        "activated_at": None,
    }
    save_data(data)
    return jsonify({"key": key, "plan": plan}), 200


@app.route('/admin/revoke', methods=['POST'])
def admin_revoke():
    """Key revoke karo"""
    token = request.headers.get("X-Admin-Token") or request.args.get("token")
    if token != ADMIN_TOKEN:
        return jsonify({"error": "Unauthorized"}), 401

    key  = (request.get_json() or {}).get("key","").upper()
    data = load_data()
    if key not in data["licenses"]:
        return jsonify({"error": "Key nahi mili"}), 404
    data["licenses"][key]["status"] = "revoked"
    save_data(data)
    return jsonify({"message": f"Key {key} revoke ho gayi"}), 200


@app.route('/admin/reset', methods=['POST'])
def admin_reset():
    """Key ka HW ID reset karo (user PC change kare to)"""
    token = request.headers.get("X-Admin-Token") or request.args.get("token")
    if token != ADMIN_TOKEN:
        return jsonify({"error": "Unauthorized"}), 401

    key  = (request.get_json() or {}).get("key","").upper()
    data = load_data()
    if key not in data["licenses"]:
        return jsonify({"error": "Key nahi mili"}), 404
    data["licenses"][key]["hw_id"]        = None
    data["licenses"][key]["activated_at"] = None
    data["licenses"][key]["status"]       = "unused"
    save_data(data)
    return jsonify({"message": f"Key {key} reset ho gayi — dobara activate ho sakti hai"}), 200


# ─── ADMIN WEB PANEL ─────────────────────────
ADMIN_HTML = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>WP Bulk Publisher — License Admin</title>
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:'Segoe UI',sans-serif;background:#0a0a0f;color:#e8e8f0;min-height:100vh;}
  .header{background:#12121a;border-bottom:1px solid #2a2a3e;padding:16px 28px;display:flex;align-items:center;gap:12px;}
  .logo{font-size:20px;font-weight:800;color:#e8e8f0;}
  .badge{background:rgba(108,99,255,0.2);color:#6c63ff;padding:3px 10px;border-radius:20px;font-size:11px;}
  .container{max-width:1100px;margin:0 auto;padding:28px;}
  .card{background:#1a1a26;border:1px solid #2a2a3e;border-radius:12px;padding:24px;margin-bottom:20px;}
  .card-title{font-size:15px;font-weight:700;margin-bottom:16px;color:#e8e8f0;}
  .form-row{display:flex;gap:10px;flex-wrap:wrap;align-items:flex-end;}
  input,select{background:#12121a;border:1px solid #2a2a3e;color:#e8e8f0;border-radius:7px;padding:8px 12px;font-size:13px;outline:none;}
  input:focus,select:focus{border-color:#6c63ff;}
  .btn{padding:9px 18px;border:none;border-radius:8px;cursor:pointer;font-size:13px;font-weight:600;}
  .btn-primary{background:#6c63ff;color:white;}.btn-primary:hover{background:#7c74ff;}
  .btn-danger{background:#ff4757;color:white;}.btn-danger:hover{background:#ff6b6b;}
  .btn-warn{background:#ffa502;color:#0a0a0f;}.btn-warn:hover{background:#ffb830;}
  table{width:100%;border-collapse:collapse;font-size:12px;}
  th{color:#6b6b8a;text-align:left;padding:8px 10px;border-bottom:1px solid #2a2a3e;font-weight:700;text-transform:uppercase;letter-spacing:1px;}
  td{padding:9px 10px;border-bottom:1px solid #1a1a26;color:#e8e8f0;}
  tr:hover td{background:rgba(108,99,255,0.04);}
  .status-active{color:#43e97b;}.status-unused{color:#ffa502;}.status-revoked{color:#ff4757;}
  .key-code{font-family:monospace;background:#12121a;padding:3px 8px;border-radius:4px;color:#6c63ff;letter-spacing:1px;}
  .result-box{background:#080810;border:1px solid #2a2a3e;border-radius:8px;padding:14px;margin-top:12px;font-family:monospace;font-size:12px;color:#43e97b;display:none;}
  .token-input{width:340px;}
  .plan-standard{color:#6c63ff;}.plan-pro{color:#a855f7;}
</style>
</head>
<body>
<div class="header">
  <div class="logo">🔑 License Admin Panel</div>
  <div class="badge">WP Bulk Publisher</div>
</div>
<div class="container">

  <!-- Auth -->
  <div class="card">
    <div class="card-title">🔐 Admin Token</div>
    <div class="form-row">
      <input type="password" id="token" class="token-input" placeholder="Admin token enter karo..."/>
      <button class="btn btn-primary" onclick="loadKeys()">🔓 Login & Keys Load Karo</button>
    </div>
  </div>

  <!-- Generate -->
  <div class="card">
    <div class="card-title">➕ New License Key Generate Karo</div>
    <div class="form-row">
      <select id="plan">
        <option value="standard">Standard</option>
        <option value="pro">Pro</option>
      </select>
      <input type="text" id="note" placeholder="Note (e.g. customer name)" style="width:220px"/>
      <button class="btn btn-primary" onclick="generateKey()">⚡ Generate Key</button>
    </div>
    <div class="result-box" id="gen-result"></div>
  </div>

  <!-- Keys Table -->
  <div class="card">
    <div class="card-title">📋 All License Keys</div>
    <div id="keys-table"><p style="color:#6b6b8a;font-size:13px;">Token enter karo aur Login karo</p></div>
  </div>
</div>

<script>
const API = window.location.origin;

async function loadKeys() {
  const token = document.getElementById('token').value;
  const res   = await fetch(API+'/admin/keys?token='+token);
  if (!res.ok) { alert('Token galat hai!'); return; }
  const data  = await res.json();
  renderTable(data);
}

async function generateKey() {
  const token = document.getElementById('token').value;
  const plan  = document.getElementById('plan').value;
  const note  = document.getElementById('note').value;
  const res   = await fetch(API+'/admin/generate?token='+token, {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({plan,note})
  });
  const d = await res.json();
  const box = document.getElementById('gen-result');
  box.style.display = 'block';
  box.textContent = '✅ Key Generated: ' + d.key + '  [' + d.plan + ']';
  box.style.color = '#43e97b';
  await loadKeys();
}

async function revokeKey(key) {
  if (!confirm('Key '+key+' revoke karo?')) return;
  const token = document.getElementById('token').value;
  await fetch(API+'/admin/revoke?token='+token, {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({key})
  });
  await loadKeys();
}

async function resetKey(key) {
  if (!confirm('Key '+key+' reset karo? (HW ID clear ho jaayega)')) return;
  const token = document.getElementById('token').value;
  await fetch(API+'/admin/reset?token='+token, {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({key})
  });
  await loadKeys();
}

function renderTable(data) {
  const keys = Object.entries(data);
  if (!keys.length) {
    document.getElementById('keys-table').innerHTML = '<p style="color:#6b6b8a">Koi key nahi hai</p>';
    return;
  }
  let html = '<table><tr><th>Key</th><th>Plan</th><th>Status</th><th>Note</th><th>HW ID</th><th>Created</th><th>Activated</th><th>Actions</th></tr>';
  for (const [key, lic] of keys) {
    const sc = 'status-'+lic.status;
    const hw = lic.hw_id ? lic.hw_id.substring(0,16)+'...' : '—';
    const cr = lic.created_at   ? lic.created_at.split('T')[0] : '—';
    const ac = lic.activated_at ? lic.activated_at.split('T')[0] : '—';
    html += `<tr>
      <td><span class="key-code">${key}</span></td>
      <td class="plan-${lic.plan}">${lic.plan}</td>
      <td class="${sc}">${lic.status}</td>
      <td>${lic.note||'—'}</td>
      <td style="font-family:monospace;font-size:11px;color:#6b6b8a">${hw}</td>
      <td style="color:#6b6b8a">${cr}</td>
      <td style="color:#6b6b8a">${ac}</td>
      <td style="display:flex;gap:6px;">
        <button class="btn btn-warn" style="padding:4px 10px;font-size:11px" onclick="resetKey('${key}')">Reset</button>
        <button class="btn btn-danger" style="padding:4px 10px;font-size:11px" onclick="revokeKey('${key}')">Revoke</button>
      </td>
    </tr>`;
  }
  html += '</table>';
  document.getElementById('keys-table').innerHTML = html;
}
</script>
</body>
</html>"""

@app.route('/admin')
def admin_panel():
    return ADMIN_HTML

@app.route('/')
def index():
    return jsonify({"app": "WP Bulk Publisher License Server", "version": "1.0"}), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
