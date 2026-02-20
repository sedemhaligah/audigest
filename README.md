# Audigest – README

## Projektbeschreibung
Audigest ist eine Webanwendung, die Audioaufnahmen transkribiert, übersetzt und zusammenfasst.  
Benutzer können sich registrieren, ihre Sitzungen speichern und die Ergebnisse später erneut aufrufen oder herunterladen.  

Das Projekt besteht aus:
- **Frontend:** Streamlit für eine einfache und interaktive Oberfläche  
- **Backend:** FastAPI für REST-Endpoints und Anbindung von KI-Modellen  
- **Datenbank:** PostgreSQL zur Speicherung von Benutzerdaten und Sitzungen  
- **Deployment:** Docker + Kubernetes, orchestriert über GitLab CI/CD  

---

## Sprachmodelle

Für die Verarbeitung von Audio- und Textdaten werden folgende Modelle genutzt:

- **whisper-3-large** – Transkription von Audio in Text  
- **llama-33-70b** – Übersetzung von Text in andere Sprachen  
- **llama-33-70b** – Zusammenfassung von Textinhalten  

Damit deckt die Anwendung die drei Kernfunktionen **Transkription**, **Übersetzung** und **Zusammenfassung** ab.

---

## Erfüllung der Anforderungen (AF1–AF8)

### 1. DevOps / Continuous Deployment  
Erfüllt – GitLab CI/CD + Kubernetes Deployment  
- Automatisierte Pipeline: Prepare → Build → Test → Deployment  

### 2. Balance zwischen technischer Komplexität und Nutzungsfreude  
Erfüllt – Benutzerfreundlich und selbsterklärend  
- Fokus auf klare UI, minimalistische Navigation  

### 3. WebUI (Streamlit)  
Erfüllt – Frontend mit Streamlit  
- Interaktiv, schnell umgesetzt, leicht erweiterbar  

### 4. Generative KI-Services und Backend-Service  
Erfüllt – myLab-Modelle + FastAPI REST-Backend  
- Nutzung von Transkriptions-, Übersetzungs- und Zusammenfassungsmodellen  
- Async, REST-konform, Swagger/OpenAPI Dokumentation  

### 5. Intuitive Bedienbarkeit  
Erfüllt – Klare Bedienstruktur, angenehme User Experience  

### 6. Stateful Backend  
Erfüllt – PostgreSQL + FastAPI-Users  
- Speicherung von Userdaten und Sitzungen  
- Login, Sessions, Account-Löschung  

### 7. Wiederverwenden von Grafiken oder Elementen  
Erfüllt – Icons & Grafiken (CC0-Lizenz) für einheitliches Design  

### 8. Dokumentation  
Erfüllt –  
- README.md 
- Swagger/OpenAPI automatisch generiert   

---

## Projektbericht

### Architektur
Die Architektur folgt einem klassischen Cloud-Native Ansatz:  

```
[ Benutzer ]
     |
     v
[ Streamlit Frontend ]
     |
     v (HTTP /api)
[ FastAPI Backend ]
     |
     +--> (asyncpg) [ PostgreSQL ]
     |
     +--> (HTTP, API-Key) [ KI-Modelle (myLab: whisper-3-large, llama-33-70b) ]
```

- **Frontend (Streamlit):** Bietet eine einfache Web-Oberfläche, über die Nutzer Audiodateien hochladen und Ergebnisse abrufen können.  
- **Backend (FastAPI):** Dient als Schnittstelle zwischen Frontend, Datenbank und KI-Modellen. Stellt REST-konforme Endpunkte bereit.  
- **Datenbank (PostgreSQL):** Speichert Benutzerinformationen, Sitzungen, Transkriptionen und Zusammenfassungen.  
- **Kubernetes:** Verwaltet Deployments, Ingress, PVCs, Stateful Sets und Secrets.  
- **CI/CD:** GitLab automatisiert Build und Deployment ins Cluster.  

---
## Deployment und Pipeline

Das Projekt wird über GitLab CI/CD deployt.  
- Build- und Test-Jobs laufen automatisch bei jedem Commit.  
- Das Deployment der Services erfolgt ebenfalls automatisch.  
- **Das Ingress-Deployment ist als manueller Job konfiguriert** und muss in der Pipeline manuell ausgelöst werden, um die Verbindung zwischen Services und externem Zugriff herzustellen.

---

## Kubernetes Ressourcenüberblick

Für die Bereitstellung der Anwendung wurden folgende Kubernetes-Ressourcen implementiert:

- **Backend (FastAPI)**
  - 1x Deployment 
  - 1x Service 

- **Frontend (Streamlit)**
  - 1x Deployment
  - 1x Service 

- **PostgreSQL**
  - 1x StatefulSet 
  - 1x Headless Service 
  - 1x Service 

- **Ingress**
  - 1x Ingress-Ressource (nginx, TLS via cert-manager, Routing `/` → Frontend, `/api` → Backend)

- **Weitere Ressourcen**
  - Secrets (Registry-Zugriff, DB-Credentials)
  - ConfigMaps / Environment Variablen
  - Persistent Volume Claims (für PostgreSQL Daten)

Damit werden die zentralen Kubernetes-Konzepte genutzt: Deployments, Services, StatefulSets, Ingress, PVCs und Secrets. Die Architektur ermöglicht skalierbare, entkoppelte Deployments mit persistenter Datenhaltung.

---

### Datenfluss
1. Nutzer lädt Audio im Frontend hoch.  
2. Datei wird ans Backend (FastAPI) gesendet.  
3. Backend verarbeitet die Anfrage mit myLab-KI-Modellen.  
4. Ergebnisse werden in PostgreSQL gespeichert.  
5. Nutzer kann Ergebnisse in Streamlit abrufen oder als PDF exportieren.  

---

### Besonderheiten
- Stateful Backend: Speicherung aller Sessions pro User → ermöglicht Historie & Wiederabruf  
- Authentifizierung: Mit fastapi-users (Login, Registrierung, Account-Löschung)  
- Skalierbarkeit: Durch Kubernetes skalierbar auf mehrere Instanzen  
- Wiederverwendbarkeit: Icons & Grafiken mit CC0-Lizenz für konsistentes UI  

---

### Herausforderungen & Lösungen
- Herausforderung: Sichere Benutzerverwaltung inkl. Löschfunktion  
  → Lösung: Integration von fastapi-users  
- Herausforderung: Automatisiertes Deployment  
  → Lösung: GitLab CI/CD Pipeline mit Build, Test und Kubernetes-Deployment  
- Herausforderung: Persistente Speicherung in Kubernetes  
  → Lösung: Nutzung von PVCs und Secrets für Datenbankzugriff  

---

### Fazit
Das Projekt erfüllt alle gestellten Anforderungen (AF1–AF8).  
Durch die Kombination von Streamlit, FastAPI, PostgreSQL und Kubernetes konnte eine moderne, skalierbare und benutzerfreundliche Lösung entwickelt werden.  
Die CI/CD-Pipeline sorgt für einen stabilen, reproduzierbaren Entwicklungs- und Deploymentprozess.  

---

## Technologiewahl

| Bereich             | Technologie                        | Warum?                                                           |
|---------------------|------------------------------------|------------------------------------------------------------------|
| **Frontend/UI**     | Streamlit                          | Schnell in Python umsetzbar und interaktiv                       |
| **Backend**         | FastAPI (eigene REST-API)          | Async, automatische Swagger/OpenAPI-Doku, REST-konform            |
| **Datenbank**       | PostgreSQL                         | Stabil, relationale Struktur für Nutzer                          |
| **Authentifizierung** | fastapi-users                    | Sichere Benutzerverwaltung inkl. Löschung                        |
| **Containerisierung** | Docker                           | Standard für portable und reproduzierbare Deployments             |
| **Orchestrierung**  | Kubernetes                         | Industriestandard, skalierbar                                    |
| **K8s-Konzepte**    | Deployments, Ingress, PVC, Secrets | Vollständige Infrastruktur                                       |
| **CI/CD**           | GitLab CI/CD                       | Automatisiertes Deployment                                       |

---

## Installation & Setup

### Voraussetzungen
- Python 3.10+
- Docker & Docker Compose
- Kubernetes (kubectl)
- GitLab für CI/CD

### Lokale Entwicklung
```bash
# Repository klonen
git clone <repo-url>
cd <repo-name>

# Backend starten
cd backend
uvicorn main:app --reload

# Frontend starten
cd frontend
streamlit run app.py
```

### Mit Docker
```bash
docker-compose up --build
```

### Kubernetes Deployment
```bash
kubectl apply -f k8s/
```

---

## Nutzung
### Lokal (Docker Compose / Dev)
- Frontend: [http://localhost:8501](http://localhost:8501) (Streamlit)  
- Backend API: [http://localhost:8000/docs](http://localhost:8000/docs) (Swagger UI)  
- Funktionen:  
  - Audio hochladen  
  - Transkription, Übersetzung, Zusammenfassung starten  
  - Ergebnisse herunterladen oder im Profil speichern  

### Kubernetes / Demo (Ingress)
Frontend: https://audigest-16667.edu.k8s.th-luebeck.dev/
Swagger UI: https://audigest-16667.edu.k8s.th-luebeck.dev/api/docs

---

## CI/CD
- Jeder Commit löst eine GitLab Pipeline aus:  
  1. Build  
  2. Tests  
  3. Docker-Image erstellen  
  4. Deployment ins Kubernetes-Cluster  

- Secrets & Konfiguration:  
  - Über GitLab Secrets verwaltet  
  - Zugang zur Container-Registry automatisiert  

---

## Lizenz
Dieses Projekt verwendet CC0-Icons und ist für Bildungszwecke erstellt.  

---
## Danksagungen

Teile dieser Dokumentation (z. B. Satzbau und Formulierungen) wurden mit Unterstützung von KI-Tools überarbeitet, um Klarheit und Lesbarkeit zu verbessern. Alle technischen Inhalte und Implementierungsdetails stammen vom Autor.


