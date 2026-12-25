
<div align="center">

# 🍽️ Saffron Courtyard
### AI Restaurant Agent

*Ask about the menu, order food, book a table or report a problem, all in one chat.*

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Pydantic AI](https://img.shields.io/badge/Pydantic_AI-Agent-E92063)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini-8E75B2)

</div>

> A student project. The restaurant and all customer data are fictional.

## ✨ Features

| Feature | What it does |
|---|---|
| 📖 Questions | Answers about menu, prices, hours, delivery and policies |
| 🛵 Orders | Calculates the total, asks for confirmation, gives an Order ID |
| 📅 Reservations | Picks a suitable table and blocks double bookings |
| 📝 Complaints | Checks the Order ID and email before recording |
| 🔒 Safety | Refuses off-topic questions and requests for other customers' data |

## 💬 Try saying

- `What is the price of chicken biryani?`
- `I want to order 2 chicken biryani to DHA.`
- `Book a table for 4 people tomorrow at 7 pm.`
- `I want to complain about my order.`

## 📁 Project files

| File | What it is |
|---|---|
| 🤖 `app.py` | Agent, tools and chat screen |
| 📕 `knowledge.pdf` | Restaurant knowledge base |
| 📄 `knowledge.txt` | Text version read by the agent |
| 🛵 `orders.csv` | Saved orders |
| 📅 `reservations.csv` | Saved reservations |
| 📝 `complaints.csv` | Saved complaints |
| 📦 `requirements.txt` | Python libraries |

## 📋 Restaurant rules

| Rule | Detail |
|---|---|
| 🕛 Opening hours | 12:00 to 23:00 (Friday from 14:00) |
| ⏰ Last delivery order | 22:15 |
| 🚚 Delivery fees | Clifton Rs 100, DHA Rs 150, Saddar Rs 200, PECHS Rs 250 |
| 💰 Minimum order | Rs 800 before delivery fee |
| 🪑 Table booking | 90 minutes, up to 30 days ahead, up to 10 people |
| ❌ Cancellations | Orders within 5 minutes, tables at least 2 hours ahead |
| 🗣️ Complaints | Valid Order ID, within 24 hours |
| 🚫 Refunds | The agent cannot promise refunds, discounts or free items |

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

<img width="1155" height="458" alt="order png" src="https://github.com/user-attachments/assets/44ee1999-a663-4f8b-b488-093e95af1fea" />
<img width="1219" height="427" alt="booking png" src="https://github.com/user-attachments/assets/8270e468-802b-486b-89d6-e8970c6c5eee" />
<img width="1194" height="403" alt="double-booking png" src="https://github.com/user-attachments/assets/fc0d1067-d500-4724-a6f1-542e5dc387cf" />
<img width="1207" height="411" alt="complaint png" src="https://github.com/user-attachments/assets/27a35a74-77c5-4a73-9d56-9d6eacdd9620" />

## 🎥 Demo video
[▶️ Watch the demo]([paste-your-link-here](https://drive.google.com/file/d/18P-ft-0f392O2GJdgzOxEvqLAP7lkKn7/view?usp=drivesdk))
