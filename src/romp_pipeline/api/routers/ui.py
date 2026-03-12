"""Landing page and interactive web UI for the ROMP API."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from romp_pipeline.api.config import settings

router = APIRouter(include_in_schema=False)

LANDING_HTML = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{project_name}</title>
<style>
:root {{
  --bg: #0f172a;
  --surface: #1e293b;
  --surface2: #334155;
  --border: #475569;
  --primary: #38bdf8;
  --primary-dark: #0284c7;
  --accent: #a78bfa;
  --success: #34d399;
  --danger: #f87171;
  --text: #f1f5f9;
  --text-muted: #94a3b8;
  --radius: 12px;
}}
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.6;
  min-height: 100vh;
}}
a {{ color: var(--primary); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}

/* Hero */
.hero {{
  text-align: center;
  padding: 4rem 1.5rem 2.5rem;
  background: linear-gradient(180deg, #1e293b 0%, var(--bg) 100%);
}}
.hero h1 {{ font-size: 2.4rem; font-weight: 800; letter-spacing: -.02em; }}
.hero h1 span {{ background: linear-gradient(135deg, var(--primary), var(--accent)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
.hero p {{ color: var(--text-muted); max-width: 560px; margin: .75rem auto 0; font-size: 1.05rem; }}
.badge {{ display: inline-block; margin-top: 1.25rem; padding: .25rem .75rem; font-size: .8rem; font-weight: 600; border-radius: 9999px; background: var(--surface); border: 1px solid var(--border); color: var(--text-muted); }}
.badge.ok {{ border-color: var(--success); color: var(--success); }}
.badge.warn {{ border-color: var(--danger); color: var(--danger); }}

/* Quick-links */
.links {{ display: flex; justify-content: center; gap: .75rem; flex-wrap: wrap; margin-top: 1.75rem; }}
.links a {{
  padding: .55rem 1.25rem; border-radius: var(--radius); font-size: .9rem; font-weight: 600;
  transition: background .15s, transform .1s;
}}
.links a:hover {{ transform: translateY(-1px); text-decoration: none; }}
.btn-primary {{ background: var(--primary-dark); color: #fff !important; }}
.btn-primary:hover {{ background: var(--primary); }}
.btn-outline {{ border: 1px solid var(--border); color: var(--text) !important; }}
.btn-outline:hover {{ background: var(--surface); }}

/* Container */
.container {{ max-width: 900px; margin: 0 auto; padding: 0 1.5rem 4rem; }}

/* Cards */
.card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.5rem;
  margin-top: 2rem;
}}
.card h2 {{ font-size: 1.25rem; margin-bottom: 1rem; font-weight: 700; }}
.card h3 {{ font-size: 1rem; margin: 1.25rem 0 .5rem; color: var(--accent); font-weight: 600; }}

/* Tabs */
.tabs {{ display: flex; gap: 0; border-bottom: 1px solid var(--border); margin-bottom: 1rem; }}
.tab-btn {{
  background: none; border: none; padding: .6rem 1.1rem; color: var(--text-muted); font-size: .9rem;
  cursor: pointer; font-weight: 600; border-bottom: 2px solid transparent; transition: .15s;
}}
.tab-btn:hover {{ color: var(--text); }}
.tab-btn.active {{ color: var(--primary); border-bottom-color: var(--primary); }}
.tab-panel {{ display: none; }}
.tab-panel.active {{ display: block; }}

/* Form */
.form-group {{ margin-bottom: 1rem; }}
.form-group label {{ display: block; font-size: .85rem; font-weight: 600; color: var(--text-muted); margin-bottom: .35rem; }}
.form-group input, .form-group textarea {{
  width: 100%; padding: .6rem .85rem; font-size: .9rem; border-radius: 8px;
  border: 1px solid var(--border); background: var(--bg); color: var(--text);
  outline: none; transition: border .15s;
}}
.form-group input:focus, .form-group textarea:focus {{ border-color: var(--primary); }}
.form-group input[type=file] {{ padding: .45rem; }}

.submit-btn {{
  background: var(--primary-dark); color: #fff; font-weight: 700; font-size: .95rem;
  padding: .65rem 1.75rem; border: none; border-radius: 8px; cursor: pointer; transition: .15s;
}}
.submit-btn:hover {{ background: var(--primary); }}
.submit-btn:disabled {{ opacity: .5; cursor: not-allowed; }}

/* Result */
.result {{
  margin-top: 1.25rem; background: var(--bg); border: 1px solid var(--border);
  border-radius: 8px; overflow: hidden;
}}
.result-header {{
  padding: .6rem 1rem; font-size: .8rem; font-weight: 700; text-transform: uppercase;
  color: var(--text-muted); border-bottom: 1px solid var(--border); letter-spacing: .05em;
}}
.result-body {{ padding: 1rem; font-family: "JetBrains Mono", "Fira Code", monospace; font-size: .85rem; white-space: pre-wrap; max-height: 400px; overflow-y: auto; }}

/* Measurements table */
.meas-table {{ width: 100%; border-collapse: collapse; }}
.meas-table th, .meas-table td {{ padding: .5rem .75rem; text-align: left; border-bottom: 1px solid var(--border); font-size: .88rem; }}
.meas-table th {{ color: var(--text-muted); font-weight: 600; font-size: .8rem; text-transform: uppercase; letter-spacing: .04em; }}
.meas-table tr:last-child td {{ border-bottom: none; }}
.meas-val {{ font-family: "JetBrains Mono", monospace; color: var(--primary); font-weight: 600; }}

/* Endpoint cards */
.endpoint {{ padding: .75rem 0; border-bottom: 1px solid var(--border); }}
.endpoint:last-child {{ border-bottom: none; }}
.method {{ display: inline-block; font-size: .75rem; font-weight: 700; padding: .15rem .55rem; border-radius: 4px; margin-right: .5rem; }}
.method.post {{ background: #166534; color: #bbf7d0; }}
.method.get {{ background: #1e40af; color: #bfdbfe; }}
.ep-path {{ font-family: monospace; font-weight: 600; }}
.ep-desc {{ color: var(--text-muted); font-size: .85rem; margin-top: .2rem; }}

/* Spinner */
.spinner {{ display: inline-block; width: 16px; height: 16px; border: 2px solid var(--text-muted); border-top-color: var(--primary); border-radius: 50%; animation: spin .6s linear infinite; margin-right: .5rem; vertical-align: middle; }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}

/* Footer */
footer {{ text-align: center; padding: 2rem 1rem; color: var(--text-muted); font-size: .82rem; }}
</style>
</head>
<body>

<div class="hero">
  <h1><span>{project_name}</span></h1>
  <p>Extract precise anthropometric body measurements from a single image using ROMP&nbsp;&amp;&nbsp;SMPL 3D reconstruction.</p>
  <div>
    <span class="badge" id="status-badge">checking&hellip;</span>
  </div>
  <div class="links">
    <a href="{prefix}/docs" class="btn-primary">Swagger UI</a>
    <a href="{prefix}/redoc" class="btn-outline">ReDoc</a>
    <a href="#try-it" class="btn-outline">Try it</a>
  </div>
</div>

<div class="container">

  <!-- Endpoints overview -->
  <div class="card">
    <h2>Endpoints</h2>
    <div class="endpoint">
      <span class="method post">POST</span><span class="ep-path">{prefix}/measure</span>
      <div class="ep-desc">Measure a single image (JSON or file upload)</div>
    </div>
    <div class="endpoint">
      <span class="method post">POST</span><span class="ep-path">{prefix}/measure/batch</span>
      <div class="ep-desc">Batch-process up to 10 images at once</div>
    </div>
    <div class="endpoint">
      <span class="method get">GET</span><span class="ep-path">{prefix}/info</span>
      <div class="ep-desc">List all available measurements with descriptions</div>
    </div>
    <div class="endpoint">
      <span class="method get">GET</span><span class="ep-path">{prefix}/health</span>
      <div class="ep-desc">ROMP availability, device info, uptime</div>
    </div>
    <div class="endpoint">
      <span class="method get">GET</span><span class="ep-path">{prefix}/health/live</span>
      <div class="ep-desc">Liveness probe (Kubernetes)</div>
    </div>
    <div class="endpoint">
      <span class="method get">GET</span><span class="ep-path">{prefix}/health/ready</span>
      <div class="ep-desc">Readiness probe (Kubernetes)</div>
    </div>
  </div>

  <!-- Try it -->
  <div class="card" id="try-it">
    <h2>Try it</h2>

    <div class="tabs">
      <button class="tab-btn active" data-tab="url">Image URL</button>
      <button class="tab-btn" data-tab="upload">File Upload</button>
    </div>

    <!-- URL Tab -->
    <div class="tab-panel active" id="tab-url">
      <div class="form-group">
        <label for="img-url">Image URL</label>
        <input id="img-url" type="url" placeholder="https://example.com/person.jpg" />
      </div>
      <div class="form-group">
        <label for="height-url">Target Height (cm)</label>
        <input id="height-url" type="number" value="176" min="30" max="300" step="0.1" />
      </div>
      <button class="submit-btn" id="btn-url">Measure</button>
    </div>

    <!-- Upload Tab -->
    <div class="tab-panel" id="tab-upload">
      <div class="form-group">
        <label for="img-file">Select Image</label>
        <input id="img-file" type="file" accept="image/*" />
      </div>
      <div class="form-group">
        <label for="height-file">Target Height (cm)</label>
        <input id="height-file" type="number" value="176" min="30" max="300" step="0.1" />
      </div>
      <button class="submit-btn" id="btn-upload">Measure</button>
    </div>

    <div class="result" id="result-box" style="display:none">
      <div class="result-header">Response</div>
      <div class="result-body" id="result-body"></div>
    </div>
  </div>

</div>

<footer>
  {project_name} v{version} &middot; Built with <a href="https://fastapi.tiangolo.com" target="_blank">FastAPI</a>
</footer>

<script>
const PREFIX = "{prefix}";

// Health badge
fetch(PREFIX + "/health").then(r => r.json()).then(d => {{
  const b = document.getElementById("status-badge");
  if (d.status === "ready") {{ b.textContent = "ROMP ready · " + d.device; b.className = "badge ok"; }}
  else {{ b.textContent = "degraded"; b.className = "badge warn"; }}
}}).catch(() => {{
  const b = document.getElementById("status-badge");
  b.textContent = "unreachable"; b.className = "badge warn";
}});

// Tabs
document.querySelectorAll(".tab-btn").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
  }});
}});

function showResult(data) {{
  const box = document.getElementById("result-box");
  const body = document.getElementById("result-body");
  box.style.display = "block";

  if (data.measurements) {{
    let html = '<table class="meas-table"><thead><tr><th>Measurement</th><th>Value (cm)</th></tr></thead><tbody>';
    for (const [k, v] of Object.entries(data.measurements)) {{
      html += `<tr><td>${{k.replace(/_/g, " ")}}</td><td class="meas-val">${{v.toFixed(2)}}</td></tr>`;
    }}
    html += "</tbody></table>";
    body.innerHTML = html;
  }} else {{
    body.textContent = JSON.stringify(data, null, 2);
  }}
}}

function setLoading(btn, on) {{
  if (on) {{ btn.disabled = true; btn.innerHTML = '<span class="spinner"></span>Processing…'; }}
  else {{ btn.disabled = false; btn.textContent = "Measure"; }}
}}

// URL submit
document.getElementById("btn-url").addEventListener("click", async function() {{
  const btn = this;
  const url = document.getElementById("img-url").value.trim();
  const height = parseFloat(document.getElementById("height-url").value);
  if (!url) {{ alert("Please enter an image URL"); return; }}

  setLoading(btn, true);
  try {{
    const resp = await fetch(PREFIX + "/measure", {{
      method: "POST",
      headers: {{"Content-Type": "application/json"}},
      body: JSON.stringify({{ image_url: url, target_height_cm: height }})
    }});
    showResult(await resp.json());
  }} catch(e) {{
    showResult({{ error: e.message }});
  }} finally {{ setLoading(btn, false); }}
}});

// Upload submit
document.getElementById("btn-upload").addEventListener("click", async function() {{
  const btn = this;
  const file = document.getElementById("img-file").files[0];
  const height = document.getElementById("height-file").value;
  if (!file) {{ alert("Please select an image file"); return; }}

  const fd = new FormData();
  fd.append("image", file);
  fd.append("target_height_cm", height);

  setLoading(btn, true);
  try {{
    const resp = await fetch(PREFIX + "/measure", {{ method: "POST", body: fd }});
    showResult(await resp.json());
  }} catch(e) {{
    showResult({{ error: e.message }});
  }} finally {{ setLoading(btn, false); }}
}});
</script>
</body>
</html>
"""


@router.get("/", response_class=HTMLResponse)
async def landing_page(request: Request):
    """Serve the interactive landing page."""
    return LANDING_HTML.format(
        project_name=settings.PROJECT_NAME,
        version=settings.VERSION,
        prefix=settings.API_V1_STR,
    )
