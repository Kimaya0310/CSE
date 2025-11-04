from flask import Flask, request, render_template_string
from utils.preprocessing import clean_csv
from detect_from_csv import detect_mitm
import tempfile

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>MITM Detection</title>
  <!-- Bootstrap CSS -->
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
  <style>
    body {
      background: linear-gradient(135deg, #f5f7fb 0%, #eef6ff 100%);
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: Inter, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial;
      padding: 2rem;
    }
    .card {
      width: 100%;
      max-width: 820px;
      border: none;
      border-radius: 16px;
      box-shadow: 0 10px 30px rgba(20,40,80,0.08);
    }
    .file-label {
      cursor: pointer;
    }
    .result-badge {
      font-size: 0.85rem;
    }
    .muted {
      color: #6c757d;
    }
    footer {
      font-size: 0.85rem;
      color: #6c757d;
      margin-top: 0.75rem;
    }
  </style>
</head>
<body>
  <div class="card p-4">
    <div class="d-flex align-items-center mb-3">
      <div class="me-3">
        <svg xmlns="http://www.w3.org/2000/svg" width="46" height="46" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.3" d="M12 1v4M12 19v4M4.2 4.2l2.8 2.8M17 17l2.8 2.8M1 12h4M19 12h4M4.2 19.8l2.8-2.8M17 7l2.8-2.8"/>
        </svg>
      </div>
      <div>
        <h3 class="mb-0">MITM Detection</h3>
        <div class="muted">Upload a network flow CSV — cleaned & rule-based detection (no ML)</div>
      </div>
    </div>

    <form method="POST" enctype="multipart/form-data" class="mb-3">
      <div class="row g-2 align-items-center">
        <div class="col-sm">
          <label class="file-label w-100">
            <input id="file-input" type="file" name="file" accept=".csv" required class="form-control visually-hidden">
            <div class="input-group">
              <input id="file-name" type="text" readonly class="form-control" placeholder="Choose a CSV file..." aria-label="File name">
              <button class="btn btn-primary" type="button" id="choose-btn">Browse</button>
            </div>
            <div class="form-text mt-1">Expected columns: <code>Source</code>, <code>Destination</code>, <code>Protocol</code>, <code>Port</code> (if available).</div>
          </label>
        </div>
        <div class="col-auto">
          <button type="submit" class="btn btn-success">Detect</button>
        </div>
      </div>
    </form>

    {% if results %}
      <div class="mt-3">
        <h5 class="mb-2">Detection Results</h5>
        <ul class="list-group">
          {% for r in results %}
            <li class="list-group-item d-flex justify-content-between align-items-start">
              <div class="ms-2 me-auto">
                <div class="fw-semibold">{{ r }}</div>
              </div>
              {% if 'No clear' in r %}
                <span class="badge bg-success rounded-pill result-badge">OK</span>
              {% else %}
                <span class="badge bg-danger rounded-pill result-badge">Alert</span>
              {% endif %}
            </li>
          {% endfor %}
        </ul>
      </div>
    {% endif %}

  </div>

  <!-- Bootstrap JS (optional) -->
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
  <script>
    // UI helpers: connect visible button to hidden file input and show filename
    const fileInput = document.getElementById('file-input');
    const chooseBtn = document.getElementById('choose-btn');
    const fileNameField = document.getElementById('file-name');

    chooseBtn.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', () => {
      const f = fileInput.files[0];
      fileNameField.value = f ? f.name : '';
    });

    // allow clicking on the text field to open file picker
    fileNameField.addEventListener('click', () => fileInput.click());
  </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def upload():
    results = None
    if request.method == "POST":
        file = request.files["file"]
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
            file.save(tmp.name)
            df = clean_csv(tmp.name)
            results = detect_mitm(df)
    return render_template_string(HTML, results=results)

if __name__ == "__main__":
    app.run(debug=True)
