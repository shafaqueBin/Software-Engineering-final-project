"""OpenAPI 3.0.3 specification for the UniClinic REST API."""


def build_openapi_spec() -> dict:
    """Return the OpenAPI 3.0.3 specification document for UniClinic."""
    return {
        "openapi": "3.0.3",
        "info": {
            "title": "UniClinic Campus Clinic & Billing API",
            "version": "1.0.0",
            "description": (
                "REST API for UniClinic covering Patient & Doctor Registry, "
                "Appointment Scheduling, Consultations, Billing & Payments, and Reporting."
            ),
        },
        "paths": {
            "/api/patients": {
                "get": {"summary": "List all patients", "responses": {"200": {"description": "OK"}}},
                "post": {
                    "summary": "Register a new patient",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["name", "university_id", "patient_type", "email"],
                                    "properties": {
                                        "name": {"type": "string"},
                                        "university_id": {"type": "string"},
                                        "patient_type": {"type": "string", "enum": ["student", "staff", "insured", "external"]},
                                        "email": {"type": "string"},
                                        "phone": {"type": "string"},
                                    },
                                }
                            }
                        },
                    },
                    "responses": {"201": {"description": "Created"}, "400": {"description": "Validation error"}},
                },
            },
            "/api/doctors": {
                "get": {"summary": "List all doctors", "responses": {"200": {"description": "OK"}}},
                "post": {
                    "summary": "Register a new doctor",
                    "responses": {"201": {"description": "Created"}, "400": {"description": "Validation error"}},
                },
            },
            "/api/appointments": {
                "get": {"summary": "List all appointments", "responses": {"200": {"description": "OK"}}},
                "post": {
                    "summary": "Book an appointment",
                    "responses": {"201": {"description": "Created"}, "400": {"description": "Slot conflict or invalid input"}},
                },
            },
            "/api/appointments/{id}/cancel": {
                "post": {"summary": "Cancel an appointment", "responses": {"200": {"description": "Cancelled"}}}
            },
            "/api/consultations": {
                "get": {"summary": "List all consultations", "responses": {"200": {"description": "OK"}}},
                "post": {
                    "summary": "Record a consultation and auto-generate invoice",
                    "responses": {"201": {"description": "Created"}},
                },
            },
            "/api/invoices": {
                "get": {"summary": "List all invoices", "responses": {"200": {"description": "OK"}}},
            },
            "/api/invoices/{id}/pay": {
                "post": {"summary": "Pay an invoice via PaymentGatewayAdapter", "responses": {"200": {"description": "Paid"}}}
            },
            "/api/reports/summary": {
                "get": {"summary": "Get daily clinic summary and notification log", "responses": {"200": {"description": "OK"}}}
            },
        },
    }


SWAGGER_DOCS_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>UniClinic — OpenAPI / Swagger Docs</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; color: #161616; }
    h1 { color: #0f62fe; }
    .endpoint { border: 1px solid #dce3ec; border-radius: 8px; padding: 0.9rem 1rem; margin: 0.75rem 0; background: #fff; }
    .method { display: inline-block; padding: 0.15rem 0.5rem; border-radius: 4px; font-weight: 700; font-size: 0.8rem; color: #fff; margin-right: 0.5rem; }
    .GET { background: #198038; }
    .POST { background: #0f62fe; }
    code { background: #f4f7fb; padding: 0.15rem 0.4rem; border-radius: 4px; }
    button { background: #0f62fe; color: #fff; border: none; padding: 0.35rem 0.7rem; border-radius: 4px; cursor: pointer; }
    pre { background: #0b1f3a; color: #e5f0ff; padding: 0.8rem; border-radius: 6px; overflow-x: auto; font-size: 0.85rem; }
  </style>
</head>
<body>
  <h1>UniClinic OpenAPI 3.0 Explorer</h1>
  <p>Raw OpenAPI specification: <a href="/openapi.json">/openapi.json</a> | <a href="/">Back to Clinic UI</a></p>
  <div id="paths"></div>
  <h3>Live Response</h3>
  <pre id="out">Click "Try GET" on any GET endpoint to inspect live JSON output.</pre>
  <script>
    fetch('/openapi.json').then(r => r.json()).then(spec => {
      const container = document.getElementById('paths');
      Object.entries(spec.paths).forEach(([path, methods]) => {
        Object.entries(methods).forEach(([method, meta]) => {
          const div = document.createElement('div');
          div.className = 'endpoint';
          const m = method.toUpperCase();
          div.innerHTML = `<span class="method ${m}">${m}</span><code>${path}</code> — ${meta.summary || ''}` +
            (m === 'GET' ? ` <button onclick="tryGet('${path}')">Try GET</button>` : '');
          container.appendChild(div);
        });
      });
    });
    function tryGet(path) {
      fetch(path).then(r => r.json()).then(d => {
        document.getElementById('out').textContent = JSON.stringify(d, null, 2);
      });
    }
  </script>
</body>
</html>
"""
