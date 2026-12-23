import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# ------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------
st.set_page_config(
    page_title="StockPilot AI",
    page_icon="📦",
    layout="wide"
)

API_URL = "http://127.0.0.1:8001"

# ------------------------------------------------
# PROFESSIONAL UI DESIGN
# ------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #F4F7FB;
}

[data-testid="stSidebar"] {
    background-color: #142238;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E5EAF2;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748B;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #142238;
    font-weight: 700;
}

div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {
    background-color: #2457D6;
    color: white;
    border-radius: 9px;
    border: none;
    font-weight: 600;
    padding: 10px 18px;
}

div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #1946B5;
    color: white;
}

div[data-testid="stForm"] {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E5EAF2;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E5EAF2;
    border-radius: 12px;
}

.page-title {
    font-size: 30px;
    font-weight: 700;
    color: #142238;
}

.page-subtitle {
    color: #64748B;
    margin-bottom: 25px;
}

.section-title {
    font-size: 19px;
    font-weight: 700;
    color: #142238;
    margin-top: 20px;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------
# HELPER FUNCTIONS
# ------------------------------------------------
def get_api_data(endpoint):
    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Backend connection error: {error}")
        return None


def get_products_list(data):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        return data.get("products", [])

    return []


def page_heading(title, subtitle):
    st.markdown(
        f'<div class="page-title">{title}</div>'
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True
    )


# ------------------------------------------------
# SIDEBAR NAVIGATION
# ------------------------------------------------
with st.sidebar:

    st.markdown(
        "<h2>📦 StockPilot AI</h2>",
        unsafe_allow_html=True
    )

    st.caption("INVENTORY INTELLIGENCE PLATFORM")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Products",
            "Record Sales",
            "Demand Forecast",
            "Reorder Recommendations"
        ]
    )

    st.divider()

    st.caption("Predict demand. Track stock. Plan replenishment.")


# ------------------------------------------------
# DASHBOARD
# ------------------------------------------------
if page == "Dashboard":

    page_heading(
        "Inventory Dashboard",
        "Monitor inventory performance and stock health."
    )

    dashboard = get_api_data("/dashboard/inventory")

    if dashboard:

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Products",
            dashboard["total_products"]
        )

        col2.metric(
            "Units in Stock",
            dashboard["total_units_in_stock"]
        )

        col3.metric(
            "Inventory Value",
            f'₹{dashboard["total_inventory_value"]:,.2f}'
        )

        col4.metric(
            "Low Stock Products",
            dashboard["low_stock_products"]
        )

        st.markdown(
            '<div class="section-title">Inventory Analytics</div>',
            unsafe_allow_html=True
        )

        chart_data = pd.DataFrame({
            "Stock Status": [
                "Healthy Stock",
                "Low Stock"
            ],
            "Products": [
                dashboard["healthy_stock_products"],
                dashboard["low_stock_products"]
            ]
        })

        fig = px.pie(
            chart_data,
            names="Stock Status",
            values="Products",
            hole=0.6,
            color="Stock Status",
            color_discrete_map={
                "Healthy Stock": "#2457D6",
                "Low Stock": "#F59E0B"
            },
            title="Product Stock Distribution"
        )

        fig.update_layout(
            template="plotly_white",
            paper_bgcolor="rgba(255,255,255,0)",
            plot_bgcolor="rgba(255,255,255,0)",
            height=400
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ------------------------------------------------
# PRODUCTS
# ------------------------------------------------
elif page == "Products":

    page_heading(
        "Product Management",
        "Manage your inventory catalog and register new products."
    )

    st.markdown(
        '<div class="section-title">Add New Product</div>',
        unsafe_allow_html=True
    )

    with st.form("add_product_form"):

        product_name = st.text_input(
            "Product Name",
            placeholder="Enter product name"
        )

        category = st.text_input(
            "Category",
            placeholder="Enter category"
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            current_stock = st.number_input(
                "Current Stock",
                min_value=0,
                step=1
            )

        with col2:
            unit_price = st.number_input(
                "Unit Price (₹)",
                min_value=0.01,
                step=10.0
            )

        with col3:
            reorder_level = st.number_input(
                "Reorder Level",
                min_value=0,
                step=1
            )

        submitted = st.form_submit_button(
            "＋ Add Product"
        )

        if submitted:

            if not product_name.strip() or not category.strip():

                st.error("Enter product name and category.")

            else:

                try:

                    response = requests.post(
                        f"{API_URL}/products",
                        json={
                            "product_name": product_name.strip(),
                            "category": category.strip(),
                            "current_stock": current_stock,
                            "unit_price": unit_price,
                            "reorder_level": reorder_level
                        },
                        timeout=10
                    )

                    response.raise_for_status()

                    st.success("Product added successfully!")
                    st.rerun()

                except requests.RequestException as error:

                    st.error(f"Unable to add product: {error}")

    st.markdown(
        '<div class="section-title">Existing Products</div>',
        unsafe_allow_html=True
    )

    products_response = get_api_data("/products")

    if products_response is not None:

        products = get_products_list(products_response)

        if products:

            st.dataframe(
                pd.DataFrame(products),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No products available.")
            # ------------------------------------------------
# RECORD SALES
# ------------------------------------------------
elif page == "Record Sales":

    page_heading(
        "Record Sales",
        "Register sales transactions and update inventory."
    )

    products_response = get_api_data("/products")

    if products_response is not None:

        products = get_products_list(products_response)

        if products:

            product_options = {
                f'{p["product_name"]} (ID: {p["product_id"]})': p
                for p in products
            }

            with st.form("record_sales_form"):

                selected_product = st.selectbox(
                    "Select Product",
                    list(product_options.keys())
                )

                product = product_options[selected_product]

                col1, col2 = st.columns(2)

                col1.metric(
                    "Available Stock",
                    f'{product["current_stock"]} units'
                )

                col2.metric(
                    "Unit Price",
                    f'₹{float(product["unit_price"]):,.2f}'
                )

                available_stock = int(product["current_stock"])

                if available_stock > 0:

                    quantity_sold = st.number_input(
                        "Quantity Sold",
                        min_value=1,
                        max_value=available_stock,
                        value=1,
                        step=1
                    )

                else:

                    quantity_sold = 0
                    st.warning("This product is out of stock.")

                unit_price = st.number_input(
                    "Sale Price (₹)",
                    min_value=0.01,
                    value=float(product["unit_price"]),
                    step=10.0
                )

                submitted = st.form_submit_button(
                    "Record Sale",
                    disabled=available_stock < 1
                )

                if submitted:

                    try:

                        response = requests.post(
                            f"{API_URL}/sales",
                            json={
                                "product_id": product["product_id"],
                                "quantity_sold": quantity_sold,
                                "unit_price": unit_price
                            },
                            timeout=10
                        )

                        response.raise_for_status()

                        st.success("Sale recorded successfully!")

                        st.json(response.json())

                        st.rerun()

                    except requests.RequestException as error:

                        st.error(f"Unable to record sale: {error}")

        else:

            st.info("Add a product before recording sales.")


# ------------------------------------------------
# DEMAND FORECAST
# ------------------------------------------------
elif page == "Demand Forecast":

    page_heading(
        "AI Demand Forecasting",
        "Predict future product demand using machine learning."
    )

    with st.container(border=True):

        product_name = st.text_input(
            "Product Name",
            value="Keyboard"
        )

        col1, col2 = st.columns(2)

        with col1:

            last_sales = st.number_input(
                "Last Recorded Daily Sales",
                min_value=0,
                value=16
            )

        with col2:

            days = st.slider(
                "Forecast Days",
                min_value=1,
                max_value=30,
                value=7
            )

        generate = st.button(
            "Generate Forecast",
            type="primary"
        )

    if generate:

        if not product_name.strip():

            st.error("Enter a product name.")

        else:

            try:

                response = requests.post(
                    f"{API_URL}/forecast/demand",
                    json={
                        "product_name": product_name.strip(),
                        "last_sales": last_sales,
                        "days": days
                    },
                    timeout=20
                )

                response.raise_for_status()

                forecast = response.json()

                st.markdown(
                    '<div class="section-title">Forecast Results</div>',
                    unsafe_allow_html=True
                )

                st.metric(
                    "Total Predicted Demand",
                    f'{forecast["total_predicted_demand"]} units'
                )

                forecast_df = pd.DataFrame(
                    forecast["predictions"]
                )

                fig = px.line(
                    forecast_df,
                    x="date",
                    y="predicted_demand",
                    markers=True,
                    title="Predicted Product Demand"
                )

                fig.update_traces(
                    line_color="#2457D6",
                    marker_size=9
                )

                fig.update_layout(
                    template="plotly_white",
                    height=400,
                    xaxis_title="Date",
                    yaxis_title="Predicted Demand"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.markdown(
                    '<div class="section-title">Daily Predictions</div>',
                    unsafe_allow_html=True
                )

                st.dataframe(
                    forecast_df,
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "Experimental forecast based on a small synthetic dataset. "
                    "Predictions are for demonstration purposes."
                )

            except requests.RequestException as error:

                st.error(f"Forecast request failed: {error}")


# ------------------------------------------------
# REORDER RECOMMENDATIONS
# ------------------------------------------------
elif page == "Reorder Recommendations":

    page_heading(
        "Smart Reorder Recommendations",
        "Calculate suggested replenishment quantities."
    )

    products_response = get_api_data("/products")

    if products_response is not None:

        products = get_products_list(products_response)

        if products:

            product_options = {
                f'{p["product_name"]} (ID: {p["product_id"]})': p
                for p in products
            }

            selected_product = st.selectbox(
                "Select Product",
                list(product_options.keys())
            )

            product = product_options[selected_product]

            st.info(
                f'Current Stock: {product["current_stock"]} units | '
                f'Reorder Level: {product["reorder_level"]} units'
            )

            if st.button(
                "Calculate Recommendation",
                type="primary"
            ):

                recommendation = get_api_data(
                    f'/products/{product["product_id"]}/reorder-recommendation'
                )

                if recommendation:

                    st.markdown(
                        '<div class="section-title">Recommendation Results</div>',
                        unsafe_allow_html=True
                    )

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Current Stock",
                        f'{recommendation["current_stock"]} units'
                    )

                    col2.metric(
                        "Predicted Demand",
                        f'{recommendation["predicted_demand"]} units'
                    )

                    col3.metric(
                        "Recommended Order",
                        f'{recommendation["recommended_reorder_quantity"]} units'
                    )

                    if recommendation["recommended_reorder_quantity"] > 0:

                        st.warning(recommendation["message"])

                    else:

                        st.success(recommendation["message"])

        else:

            st.info("Add products before generating recommendations.")
