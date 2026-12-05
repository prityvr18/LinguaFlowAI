# LinguaFlowAI



### Real-Time Multilingual AI Transcription



**Every voice. Every language. Instantly in text.**



LinguaFlowAI is a Generative AI-powered application that converts live speech into text using the Gemini Live API. It uses real-time audio streaming to capture speech and display transcription results through a web interface.



## Key Features



- Real-time speech-to-text transcription.

- Multilingual speech recognition.

- Live audio streaming using WebSockets.

- Gemini Live API integration.

- Automatic transcript storage in PostgreSQL.

- Transcript history retrieval.

- CRUD operations to create, read, update, and delete transcripts.



## Technology Stack



| Category | Technologies |

|---|---|

| Generative AI | Google Gemini Live API |

| NLP | Natural-language transcription processing |

| Deep Learning | Pretrained speech-recognition model |

| Frontend | HTML, CSS, JavaScript |

| Backend | Python, FastAPI |

| Real-time Communication | WebSockets |

| Database | PostgreSQL |

| ORM | SQLAlchemy |

| Data Validation | Pydantic |



## System Architecture



1. The user provides live audio through the frontend microphone.

2. The frontend streams audio to the FastAPI backend through WebSockets.

3. The backend communicates with the Gemini Live API.

4. Gemini processes the audio and returns transcription results.

5. The frontend displays the transcription.

6. Completed transcripts are automatically saved in PostgreSQL.

7. Users can retrieve and manage transcript records through CRUD APIs.



## Project Structure



```text

LinguaFlowAI/
â”‚
â”œâ”€â”€ backend/
â”‚   â”œâ”€â”€ app/
â”‚   â”‚   â”œâ”€â”€ models/
â”‚   â”‚   â”‚   â””â”€â”€ transcript.py
â”‚   â”‚   â”œâ”€â”€ routes/
â”‚   â”‚   â”‚   â””â”€â”€ transcripts.py
â”‚   â”‚   â”œâ”€â”€ schemas/
â”‚   â”‚   â”‚   â””â”€â”€ transcript.py
â”‚   â”‚   â”œâ”€â”€ services/
â”‚   â”‚   â”‚   â””â”€â”€ transcription_service.py
â”‚   â”‚   â”œâ”€â”€ config.py
â”‚   â”‚   â”œâ”€â”€ database.py
â”‚   â”‚   â”œâ”€â”€ dependencies.py
â”‚   â”‚   â””â”€â”€ main.py
â”‚   â”‚
â”‚   â”œâ”€â”€ convert_audio.py
â”‚   â”œâ”€â”€ create_tables.py
â”‚   â””â”€â”€ requirements.txt
â”‚
â”œâ”€â”€ frontend/
â”‚   â””â”€â”€ index.html
â”‚
â”œâ”€â”€ .gitignore
â”œâ”€â”€ LICENSE
â””â”€â”€ README.md
```



## Installation and Setup



### 1. Clone the repository



```bash

git clone YOUR_GITHUB_REPOSITORY_URL

cd LinguaFlowAI

```



### 2. Create and activate a virtual environment



```bash

cd backend

python -m venv venv

```



Windows PowerShell:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



### 3. Install dependencies



```bash

pip install -r requirements.txt

```



### 4. Configure environment variables



Create a `.env` file inside the backend directory:



```env

GEMINI_API_KEY=your_gemini_api_key

DATABASE_URL=your_postgresql_connection_string

```



Never commit your `.env` file or expose API keys and database credentials.



### 5. Run the application



From the backend directory:



```bash

uvicorn app.main:app --reload

```



Open the API documentation:



```text

http://127.0.0.1:8000/docs

```



Open the frontend by serving the `frontend` directory locally or through the configured application frontend.



## Database



LinguaFlowAI uses PostgreSQL to persist transcription records.



Implemented database operations:



- Create transcripts.

- Retrieve individual transcripts.

- Retrieve transcript history.

- Update transcripts.

- Delete transcripts.



## Project Status



Core real-time transcription, backend APIs, and PostgreSQL persistence have been implemented. GitHub setup and deployment are in progress.



## License



This project is licensed under the MIT License.


