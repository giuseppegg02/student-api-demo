# Mini Catalog API

Progetto FastAPI pensato per spiegare ai ragazzi cosa sia una API utilizzando un semplice catalogo di oggetti scolastici.

## Requisiti

- Python 3.11+

## Installazione

```powershell
cd C:\Users\pietr\student-api-demo
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Variabili d'ambiente

Per l'endpoint AI è necessario configurare la chiave di Gemini (Google AI Studio).

```powershell
$env:GEMINI_API_KEY = "la_tua_chiave"
# facoltativo: scegli un modello differente
$env:GEMINI_MODEL = "gemini-2.5-flash"
```

## Avvio del server

```powershell
uvicorn app.main:app --reload
```

Apri <http://127.0.0.1:8000/docs> per usare la documentazione interattiva e mostrare le richieste HTTP agli studenti.

## Struttura degli endpoint

- `GET /` – messaggio introduttivo e definizione di API (`200 OK`).
- `GET /items` – elenco degli oggetti presenti nel catalogo (`200 OK`).
- `GET /items/{id}` – dettaglio di un oggetto (`200 OK` se trovato, `404 Not Found` altrimenti).
- `POST /items` – crea un nuovo oggetto (serve un JSON con `name` e `description`) (`201 Created`).
- `PUT /items/{id}` – aggiorna parte o tutto l'oggetto (`200 OK` se aggiornato, `404 Not Found` se l'id non esiste).
- `DELETE /items/{id}` – rimuove un oggetto (`204 No Content` se eliminato, `404 Not Found` se assente).
- `GET /ai/answer?question=...` – inoltra la domanda al modello Gemini e restituisce la risposta generata (`200 OK`, `400 Bad Request` per domande invalide, `502 Bad Gateway` se Gemini fallisce).

## Dimostrazione in classe

1. Mostra la pagina `/docs` e prova le chiamate con gli studenti.
2. Fai aggiungere un oggetto (POST) e verificare che appaia nella lista (GET).
3. Prova un aggiornamento o una cancellazione per spiegare i diversi metodi HTTP.
4. Confronta una domanda posta all'endpoint `/ai/answer` con una risposta scritta a mano per discutere pregi e limiti dei LLM.

Esempio rapido per l'AI endpoint:

```powershell
curl "http://127.0.0.1:8000/ai/answer?question=Cos'%C3%A8%20una%20API%3F"
```

## Test automatici

```powershell
pytest
```

I test usano il `TestClient` di FastAPI per simulare le chiamate HTTP e verificare il comportamento CRUD.
