# StockPilot AI

AI-Powered Inventory Intelligence
and Predictive Replenishment Platform.

## Overview

StockPilot AI is an inventory management
backend that helps businesses manage products,
track sales, monitor stock levels and calculate
inventory analytics.

## Technology Stack

- Python
- FastAPI
- Supabase PostgreSQL
- Pydantic
- Uvicorn

## Features

- Product management (CRUD)
- Sales recording and history
- Automatic stock deduction
- Low-stock alerts
- Reorder quantity recommendations
- Stock replenishment API
- Sales analytics
- Inventory dashboard analytics

## Backend API

- POST /products
- GET /products
- GET /products/{product_id}
- PUT /products/{product_id}
- DELETE /products/{product_id}
- GET /products/alerts/low-stock
- POST /products/{product_id}/restock
- POST /sales
- GET /sales
- GET /sales/analytics
- GET /dashboard/inventory

## Database

Supabase PostgreSQL:
- products
- sales

## Run Locally

Install dependencies:

pip install -r requirements.txt

Start the backend:

python -m uvicorn backend.app.main:app --reload --port 8001

Swagger documentation:

http://127.0.0.1:8001/docs

## Project Status

Backend inventory and sales APIs implemented.
Machine-learning forecasting and frontend
development are planned next.