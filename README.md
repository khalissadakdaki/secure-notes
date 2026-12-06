# SecureNotes — mini app pour le Projet 3 (DevSecOps)

Petite app Flask + SQLite (requêtes paramétrées, en-têtes de sécurité, CSP stricte),
construite pour être scannée par un pipeline DevSecOps Jenkins.

## Lancer
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python app.py          # http://localhost:5000

## Tests
    python -m pytest -v

## API
GET /health · GET /api/info · GET/POST /api/notes · DELETE /api/notes/<id>

## Pipeline (Jenkinsfile)
Checkout, Gitleaks (secrets), Install, Bandit (SAST), pip-audit (dépendances),
pytest, build Docker, Trivy (image), push Docker Hub, pull, déploiement (port 5001),
vérification, OWASP ZAP (DAST).
