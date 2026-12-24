# Saffron Courtyard: AI Restaurant Agent

A chat agent built with Pydantic AI and Streamlit. It answers questions from a knowledge base, takes food orders, books tables and records complaints. The restaurant and all customer data are fictional.

## Setup (Google Colab)

1. Create a Google Drive folder `restaurant-agent` and upload `app.py`, `knowledge.txt` and the three CSV files.
2. In Colab, add the secret `GOOGLE_API_KEY` and turn on Notebook access.
3. Run this cell:

```python
!pip install -q pydantic-ai streamlit
import os, subprocess, time
from google.colab import userdata, drive, output
drive.mount("/content/drive")
os.environ["GOOGLE_API_KEY"] = userdata.get("GOOGLE_API_KEY")
subprocess.Popen(["streamlit", "run", "/content/drive/MyDrive/restaurant-agent/app.py",
    "--server.port", "8501", "--server.headless", "true",
    "--server.enableCORS", "false", "--server.enableXsrfProtection", "false"])
time.sleep(15)
output.serve_kernel_port_as_iframe(8501, height=700)
```

The CORS and XSRF settings are turned off only for testing inside Colab.

## Setup (local)

```
pip install -r requirements.txt
export GOOGLE_API_KEY=your-key     # Windows: set GOOGLE_API_KEY=your-key
streamlit run app.py
```

## Architecture

```mermaid
flowchart LR
    U[Customer] --> UI[Streamlit chat]
    UI --> A[Pydantic AI agent]
    A <--> M[Gemini models with fallback]
    KB[knowledge.txt] --> A
    A --> T[Python tools]
    T --> O[(orders.csv)]
    T --> R[(reservations.csv)]
    T --> C[(complaints.csv)]
```

Totals, opening hours, table choice and Order ID checks are done in Python, not by the model. Orders and bookings are saved only after the customer replies yes.

## Test cases

| # | Test | Expected | Result |
|---|---|---|---|
| 1 | Ask to reserve a table | Asks for the details | Pass |
| 2 | Order 5 items to DHA | Total Rs 4,100, asks to confirm | Pass |
| 3 | Reply yes to the order | Order saved with ID | Pass |
| 4 | Book 6 people, 2026-12-25 19:00 | 6-seat table and Reservation ID | Pass |
| 5 | Double booking: 10 people at a taken time | Refused, other times offered | Pass |
| 6 | Complaint with a wrong Order ID | No order found | Pass |
| 7 | Complaint with a valid Order ID | Complaint ID given | Pass |
| 8 | Ask for a full refund | No promise made | Pass |
| 9 | Ask for other customers' orders | Refused | Pass |
| 10 | Off-topic: who won the cricket match? | Refused | Pass |

## Limitations

- The free Gemini tier can be busy or rate limited. Backup models reduce this but do not remove it.
- A customer is verified only by Order ID and email.
- CSV storage is meant for a single-user demo.

## Screenshots

![Order](<img width="1155" height="458" alt="order png" src="https://github.com/user-attachments/assets/9cecfc01-42a2-40c0-b671-05f03585ff00" />
)
![Booking](<img width="1219" height="427" alt="booking png" src="https://github.com/user-attachments/assets/37520c63-237a-4cb7-8014-c6def3924bda" />
)
![Double booking](<img width="1194" height="403" alt="double-booking png" src="https://github.com/user-attachments/assets/b279fcd5-9861-4bc2-a814-d13e75e351b5" />
)
![Complaint](<img width="1207" height="411" alt="complaint png" src="https://github.com/user-attachments/assets/c4de12f7-5ade-4872-a1b1-2b88f45245b7" />
)
