# StockPilot AI
### Intelligent Inventory Management & Demand Forecasting

StockPilot AI is a full-stack inventory intelligence platform designed to help businesses manage products, track sales, monitor stock levels, analyze business performance, and make informed inventory replenishment decisions.

**Built with:** Python, FastAPI, Streamlit, Supabase PostgreSQL, Scikit-learn, and Plotly.

---

## Key Features

- **Inventory Management:** Add, view, update, and delete products.
- **Sales Management:** Record sales and automatically update stock.
- **Sales Analytics:** Analyze daily revenue, product-wise sales, and transactions.
- **Low-Stock Alerts:** Identify products requiring replenishment.
- **Demand Forecasting:** Generate experimental ML-based demand predictions.
- **Smart Reorder Recommendations:** Calculate target stock and suggested reorder quantities.
- **Authentication:** Supabase registration and login with JWT-based authentication.
- **Role-Based Access:** Separate Admin and Staff permissions.
- **Interactive Dashboard:** Visualize inventory and business metrics.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | Python, FastAPI |
| Database | Supabase PostgreSQL |
| Authentication | Supabase Auth, JWT |
| Validation | Pydantic |
| Machine Learning | Scikit-learn, Random Forest |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly |
| Testing | Pytest, pytest-cov |
| API Server | Uvicorn |
| Version Control | Git, GitHub |
---

## System Architecture

```text
                    USER
                      |
                      v
              STREAMLIT FRONTEND
                      |
                      v
                FASTAPI BACKEND
                      |
          +-----------+-----------+
          |           |           |
          v           v           v
      SUPABASE     AUTH &       ML SERVICES
      DATABASE     RBAC             |
          |           |             |
          v           v             v
      Products    Admin/Staff   Demand Forecasting
      Sales       Permissions   Reorder Logic
          |           |             |
          +-----------+-------------+
                      |
                      v
             INVENTORY ANALYTICS
                      |
                      v
             REORDER RECOMMENDATIONS
```

## Project Structure

```text
StockPilot-AI/
|
|-- backend/
|   |-- app/
|       |-- main.py
|       |-- schemas.py
|       |-- database.py
|       |-- auth.py
|       |-- auth_routes.py
|
|-- frontend/
|   |-- app.py
|
|-- ml/
|   |-- models/
|   |-- notebooks/
|   |-- src/
|       |-- demand_forecasting.py
|       |-- forecast_service.py
|       |-- reorder_service.py
|
|-- datasets/
|   |-- raw/
|   |-- processed/
|
|-- tests/
|   |-- test_api.py
|   |-- test_auth.py
|   |-- test_auth_routes.py
|   |-- test_forecast_service.py
|   |-- test_products.py
|   |-- test_reorder.py
|   |-- test_sales.py
|
|-- docs/
|   |-- screenshots/
|
|-- requirements.txt
|-- .gitignore
|-- README.md
```

---
---

## API Endpoints

StockPilot AI provides REST APIs through FastAPI.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome |
| GET | `/health` | Check API health |
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | Authenticate a user |
| GET | `/auth/me` | Get current user details |
| GET | `/products` | List products |
| POST | `/products` | Add a product |
| GET | `/products/{product_id}` | Get product details |
| PUT | `/products/{product_id}` | Update a product |
| DELETE | `/products/{product_id}` | Delete a product |
| POST | `/sales` | Record a sale |
| GET | `/sales` | View sales transactions |
| GET | `/sales/analytics` | Retrieve sales analytics |
| POST | `/forecast/demand` | Generate demand forecast |

**Interactive API Documentation:** `http://127.0.0.1:8001/docs`

## Authentication and Role-Based Access Control

- User registration and login are handled through Supabase Authentication.
- JWT tokens are used to authenticate API requests.
- **Admin:** Can add, update, and delete products.
- **Staff:** Can view inventory, record sales, and access analytics.
- User roles are stored in a dedicated Supabase `user_roles` table.
- Backend authorization checks enforce role-based permissions.

---
---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Anu25102005/StockPilot-AI.git
cd StockPilot-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it in Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_SECRET_KEY=your_backend_secret_key
```

Configure your Supabase project and required database tables before running the application.

**Important:** Never commit your `.env` file or expose your secret keys.

### 5. Start the FastAPI Backend

Open a terminal in the project directory:

```bash
python -m uvicorn backend.app.main:app --reload --port 8001
```

Backend: `http://127.0.0.1:8001`

API Documentation: `http://127.0.0.1:8001/docs`

### 6. Start the Streamlit Frontend

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

Frontend: `http://localhost:8501`

Keep both terminals running while using the application.

---
---

## Testing

Automated tests are implemented using Pytest and pytest-cov.

Run the test suite with coverage:

```bash
python -m pytest tests --cov=backend --cov=ml --cov-report=term-missing --cov-report=html
```

### Latest Test Results

| Metric | Result |
|---|---:|
| Total tests | 61 |
| Passed | 61 |
| Failed | 0 |
| Overall code coverage | 92% |

An HTML coverage report is generated in the `htmlcov/` directory.

## Machine Learning and Forecasting

StockPilot AI includes an experimental demand forecasting module built using Scikit-learn and Random Forest.

- Uses historical sales information and product-related features.
- Generates estimated future product demand.
- Supports inventory planning and replenishment decisions.
- Reorder recommendations use a separate rule-based approach based on sales activity and stock thresholds.

**Note:** The forecasting model is experimental and has been evaluated using a small demonstration dataset. Its predictions should not be treated as production-grade forecasts. Further validation with larger, real-world sales datasets is required.

---
---

## Application Screenshots

StockPilot AI provides six workspaces for managing inventory operations and analyzing business performance.

### 1. Inventory Dashboard
Displays inventory KPIs, stock distribution, inventory value, and low-stock product summaries.

![Inventory Dashboard](docs/screenshots/dashboard.png)

### 2. Product Management
Manage product information, monitor stock quantities, and maintain inventory records.

![Product Management](docs/screenshots/products.png)

### 3. Sales Management
Record customer sales and automatically update available inventory quantities.

![Sales Management](docs/screenshots/sales.png)

### 4. Sales Analytics
Analyze revenue trends, product-wise sales performance, and transaction history.

![Sales Analytics](docs/screenshots/analytics.png)

### 5. Demand Forecasting
View experimental machine learning-based product demand predictions.

![Demand Forecasting](docs/screenshots/forecast.png)

### 6. Reorder Recommendations
Identify products requiring replenishment and review suggested reorder quantities.

![Reorder Recommendations](docs/screenshots/reorder.png)

---

## Deployment Status

StockPilot AI is deployed using Render and Streamlit Community Cloud.

- **Frontend:** [Launch StockPilot AI](https://stockpilot-ai-xopks4gaxmwvyh3bsd4g46.streamlit.app/)
- **Backend:** [FastAPI Backend](https://stockpilot-ai-backend-zmlg.onrender.com/)
- **API Documentation:** [Swagger UI](https://stockpilot-ai-backend-zmlg.onrender.com/docs)
- **Source Code:** [GitHub Repository](https://github.com/Anu25102005/StockPilot-AI)

### Deployment Architecture

- Frontend hosted on Streamlit Community Cloud.
- FastAPI backend hosted on Render.
- Supabase PostgreSQL used for database management and authentication.
- Machine learning model used for experimental demand forecasting.

**Note:** The Render free-tier service may spin down after inactivity, resulting in a delay when the backend receives its first request.

## Future Enhancements

- Improve forecasting with larger real-world datasets.
- Add automated purchase order generation.
- Implement email and low-stock notifications.
- Deploy the application to a cloud platform.
- Add application monitoring and performance optimization.

## Author

**Anu A **

Computer Science and Engineering Student

- GitHub: [Anu25102005](https://github.com/Anu25102005)

---