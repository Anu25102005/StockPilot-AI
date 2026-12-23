\# StockPilot AI – Intelligent Inventory Management \& Demand Forecasting



An AI-powered inventory intelligence platform that helps businesses manage products, track sales, monitor stock levels, forecast product demand, and make data-driven replenishment decisions.



\## Overview



StockPilot AI is a full-stack inventory management application built using Python, FastAPI, Streamlit, Supabase PostgreSQL, and Machine Learning.



The platform combines inventory tracking, sales analytics, demand forecasting, and automated reorder recommendations in a unified dashboard.



\## Key Features



\- \*\*Inventory Management:\*\* Add, view, update, and delete products.

\- \*\*Sales Management:\*\* Record sales and automatically update inventory.

\- \*\*Low-Stock Alerts:\*\* Identify products that require replenishment.

\- \*\*Demand Forecasting:\*\* Generate experimental ML-based demand predictions.

\- \*\*Smart Reorder Recommendations:\*\* Calculate suggested replenishment quantities.

\- \*\*Inventory Analytics:\*\* Monitor inventory value, product counts, and stock levels.

\- \*\*Interactive Dashboard:\*\* Visualize inventory and business metrics.

\- \*\*REST API:\*\* Backend services built using FastAPI.



\## Technology Stack



| Component | Technologies |

|---|---|

| Frontend | Streamlit |

| Backend | Python, FastAPI |

| Database | Supabase PostgreSQL |

| Data Validation | Pydantic |

| Machine Learning | Scikit-learn, Random Forest |

| Data Processing | Pandas, NumPy |

| Visualization | Plotly |

| API Server | Uvicorn |

| Version Control | Git, GitHub |



\## System Architecture



```text

&#x20;            USER

&#x20;              |

&#x20;              v

&#x20;      STREAMLIT FRONTEND

&#x20;              |

&#x20;              v

&#x20;         FASTAPI BACKEND

&#x20;              |

&#x20;      +-------+--------+

&#x20;      |                |

&#x20;      v                v

&#x20;SUPABASE DATABASE   ML SERVICES

&#x20;      |                |

&#x20;      v                v

&#x20;Products \& Sales   Demand Forecasting

&#x20;      |                |

&#x20;      +-------+--------+

&#x20;              |

&#x20;              v

&#x20;     REORDER RECOMMENDATIONS

&#x20;              |

&#x20;              v

&#x20;      INVENTORY DASHBOARD

```



\## Project Structure



```text

StockPilot-AI/

│

├── backend/

│   └── app/

│       ├── main.py

│       ├── schemas.py

│       └── database.py

│

├── frontend/

│   └── app.py

│

├── ml/

│   ├── models/

│   ├── notebooks/

│   └── src/

│       ├── demand\_forecasting.py

│       ├── forecast\_service.py

│       └── reorder\_service.py

│

├── datasets/

│   ├── raw/

│   └── processed/

│

├── docs/

│   └── architecture/

│

├── .gitignore

└── README.md

```



\## Backend API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | / | API welcome |

| GET | /health | Health check |

| POST | /products | Add product |

| GET | /products | Get products |

| GET | /products/{product\_id} | Get product details |

| PUT | /products/{product\_id} | Update product |

| DELETE | /products/{product\_id} | Delete product |

| GET | /products/alerts/low-stock | Low-stock alerts |

| POST | /products/{product\_id}/restock | Restock product |

| POST | /sales | Record sale |

| GET | /sales | Sales history |

| GET | /sales/analytics | Sales analytics |

| GET | /dashboard/inventory | Inventory analytics |

| POST | /forecast/demand | Forecast demand |

| GET | /products/{product\_id}/reorder-recommendation | Reorder recommendation |



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone https://github.com/Anu25102005/StockPilot-AI.git

cd StockPilot-AI

```



\### 2. Create a virtual environment



```bash

python -m venv venv

```



\### 3. Activate the environment



Windows PowerShell:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



\### 4. Install dependencies



Install the project dependencies listed in your requirements file, if available:



```bash

pip install -r requirements.txt

```



\### 5. Configure environment variables



Create a `.env` file in the project root.



Configure your Supabase project URL and backend secret key using the environment variable names expected by `backend/app/database.py`.



Never upload `.env` or secret keys to GitHub.



\### 6. Start the backend



```bash

python -m uvicorn backend.app.main:app --reload --port 8001

```



Backend:



http://127.0.0.1:8001



\### 7. Open API documentation



http://127.0.0.1:8001/docs



\### 8. Start the frontend



Open a second terminal:



```bash

python -m streamlit run frontend/app.py

```



Frontend:



http://localhost:8501



\## Machine Learning



The project includes a Random Forest-based demand forecasting module.



The model uses historical sales-related features to generate future demand estimates.



The forecasts and reorder recommendations are experimental and currently use a small synthetic dataset. They require validation with real historical business data before production use.



\## Future Enhancements



\- Improve forecasting using larger real-world sales datasets.

\- Add user authentication and role-based access.

\- Implement automated purchase order generation.

\- Add real-time inventory notifications.

\- Improve model evaluation and forecasting accuracy.

\- Deploy the application to a cloud platform.



\## Project Status



Core frontend, backend, inventory management, sales operations, demand forecasting, and reorder recommendation modules have been implemented and tested locally.

\## 📸 Application Screenshots



\### 1. Dashboard

!\[StockPilot AI Dashboard](docs/screenshots/dashboard.png)



\### 2. Product Management

!\[Product Management](docs/screenshots/products.png)



\### 3. Sales Management

!\[Sales Management](docs/screenshots/sales.png)



\### 4. Demand Forecasting

!\[Demand Forecasting](docs/screenshots/forecast.png)



\### 5. Reorder Recommendations

!\[Reorder Recommendations](docs/screenshots/reorder.png)## Author



\*\*Anu\*\*



Computer Science and Engineering  

GitHub: https://github.com/Anu25102005



\---



\*StockPilot AI – Turning inventory data into smarter business decisions.\*



