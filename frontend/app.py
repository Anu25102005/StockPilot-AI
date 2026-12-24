
import os
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="StockPilot AI | Inventory Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = os.getenv("API_URL", "http://127.0.0.1:8001")


# ==========================================
# SESSION STATE
# ==========================================

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "user" not in st.session_state:
    st.session_state.user = None


# ==========================================
# API HELPER FUNCTIONS
# ==========================================

def get_headers():
    token = st.session_state.get("access_token")

    if token:
        return {"Authorization": f"Bearer {token}"}

    return {}


def api_get(endpoint):
    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            headers=get_headers(),
            timeout=15
        )

        if response.status_code == 401:
            st.session_state.access_token = None
            st.session_state.user = None
            st.error("Your session has expired. Please log in again.")
            st.rerun()

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Backend request failed: {error}")
        return None


def api_post(endpoint, payload, timeout=20):
    try:
        response = requests.post(
            f"{API_URL}{endpoint}",
            json=payload,
            headers=get_headers(),
            timeout=timeout
        )

        if response.status_code == 401:
            st.session_state.access_token = None
            st.session_state.user = None
            st.error("Your session has expired. Please log in again.")
            st.rerun()

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Request failed: {error}")
        return None


def get_products_list(data):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        return data.get("products", [])

    return []


def heading(title, subtitle):
    st.markdown(
        f'<div class="main-title">{title}</div>'
        f'<div class="subtitle">{subtitle}</div>',
        unsafe_allow_html=True
    )


def section(title):
    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )


# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F5F7FB;
}

[data-testid="stSidebar"] {
    background: #142238;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

[data-testid="stSidebar"] .stRadio label {
    font-weight: 500;
}

[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border: 1px solid #E5EAF2;
    border-radius: 14px;
    box-shadow: 0 3px 12px rgba(20,34,56,0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748B;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #142238;
    font-weight: 800;
}

.stButton > button,
.stFormSubmitButton > button {
    background: #2457D6;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
    padding: 10px 18px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #1946B5;
    color: white;
}

[data-testid="stForm"] {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #E5EAF2;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E5EAF2;
    border-radius: 12px;
}

.main-title {
    font-size: 30px;
    font-weight: 800;
    color: #142238;
}

.subtitle {
    color: #64748B;
    margin-bottom: 25px;
}

.section-heading {
    font-size: 19px;
    font-weight: 700;
    color: #142238;
    margin-top: 22px;
    margin-bottom: 14px;
}

.brand {
    font-size: 23px;
    font-weight: 800;
}

.sidebar-caption {
    color: #AAB8CC;
    font-size: 11px;
    letter-spacing: 1px;
}

.info-card {
    background: white;
    border: 1px solid #E5EAF2;
    border-radius: 14px;
    padding: 18px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# LOGIN AND REGISTRATION
# ==========================================

if not st.session_state.access_token:

    st.markdown(
        "<h1 style='text-align:center;color:#142238;'>📦 StockPilot AI</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;color:#64748B;'>"
        "AI-Powered Inventory Intelligence Platform"
        "</p>",
        unsafe_allow_html=True
    )

    st.write("")

    left, center, right = st.columns([1, 1.3, 1])

    with center:

        login_tab, register_tab = st.tabs(["Login", "Register"])

        # LOGIN
        with login_tab:

            st.subheader("Welcome Back")

            with st.form("login_form"):

                email = st.text_input("Email Address")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                login_button = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

                if login_button:

                    if not email.strip() or not password:
                        st.error("Please enter your email and password.")

                    else:

                        try:
                            response = requests.post(
                                f"{API_URL}/auth/login",
                                json={
                                    "email": email.strip(),
                                    "password": password
                                },
                                timeout=20
                            )

                            if response.status_code == 200:

                                result = response.json()

                                st.session_state.access_token = result["access_token"]
                                st.session_state.user = result["user"]

                                st.success("Login successful!")
                                st.rerun()

                            else:
                                st.error(
                                    response.json().get(
                                        "detail",
                                        "Login failed."
                                    )
                                )

                        except requests.RequestException:
                            st.error(
                                "Unable to connect to the backend. "
                                "Check whether FastAPI is running."
                            )

        # REGISTRATION
        with register_tab:

            st.subheader("Create an Account")

            st.info(
                "New accounts receive the Staff role by default."
            )

            with st.form("register_form"):

                new_email = st.text_input(
                    "Email Address",
                    key="register_email"
                )

                new_password = st.text_input(
                    "Password",
                    type="password",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                register_button = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if register_button:

                    if not new_email.strip() or not new_password:
                        st.error("Please complete all fields.")

                    elif new_password != confirm_password:
                        st.error("Passwords do not match.")

                    elif len(new_password) < 8:
                        st.error("Password must contain at least 8 characters.")

                    else:

                        try:
                            response = requests.post(
                                f"{API_URL}/auth/register",
                                json={
                                    "email": new_email.strip(),
                                    "password": new_password
                                },
                                timeout=20
                            )

                            if response.status_code == 200:

                                result = response.json()

                                if result.get("access_token"):
                                    st.session_state.access_token = result["access_token"]
                                    st.session_state.user = result["user"]
                                    st.success("Registration successful!")
                                    st.rerun()

                                else:
                                    st.success(result.get("message"))
                                    st.info(
                                        "Please confirm your email before logging in."
                                    )

                            else:
                                st.error(
                                    response.json().get(
                                        "detail",
                                        "Registration failed."
                                    )
                                )

                        except requests.RequestException:
                            st.error(
                                "Unable to connect to the backend."
                            )

    st.stop()


# ==========================================
# AUTHENTICATED USER DETAILS
# ==========================================

user = st.session_state.user or {}
user_role = user.get("role", "staff").lower()
user_email = user.get("email", "User")

is_admin = user_role == "admin"


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(
        '<div class="brand">📦 StockPilot AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-caption">'
        'INVENTORY INTELLIGENCE PLATFORM'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.caption("ACCOUNT")

    st.write("Account: Active")
    st.write(f"Role: {user_role.upper()}")

    st.divider()

    st.caption("WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Products",
            "Record Sales",
            "Sales Analytics",
            "Demand Forecast",
            "Reorder Recommendations"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("SMART INVENTORY MANAGEMENT")

    st.markdown("""
    <div class="sidebar-caption">
    Track inventory.<br>
    Forecast demand.<br>
    Optimize replenishment.
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    if st.button("Logout", use_container_width=True):

        st.session_state.access_token = None
        st.session_state.user = None

        st.rerun()


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    heading(
        "Inventory Dashboard",
        "Monitor your inventory performance and business operations."
    )

    dashboard = api_get("/dashboard/inventory")

    if dashboard:

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Products",
            dashboard.get("total_products", 0)
        )

        col2.metric(
            "Units in Stock",
            dashboard.get("total_units_in_stock", 0)
        )

        col3.metric(
            "Inventory Value",
            f'₹{dashboard.get("total_inventory_value", 0):,.2f}'
        )

        col4.metric(
            "Low Stock Products",
            dashboard.get("low_stock_products", 0)
        )

        section("Inventory Analytics")

        chart_col, details_col = st.columns([1.5, 1])

        with chart_col:

            chart_data = pd.DataFrame({
                "Stock Status": [
                    "Healthy Stock",
                    "Low Stock"
                ],
                "Products": [
                    dashboard.get("healthy_stock_products", 0),
                    dashboard.get("low_stock_products", 0)
                ]
            })

            fig = px.pie(
                chart_data,
                names="Stock Status",
                values="Products",
                hole=0.65,
                color="Stock Status",
                color_discrete_map={
                    "Healthy Stock": "#2457D6",
                    "Low Stock": "#F59E0B"
                },
                title="Stock Distribution"
            )

            fig.update_layout(
                template="plotly_white",
                height=380,
                margin=dict(t=55, b=20, l=20, r=20),
                legend_title_text=""
            )

            st.plotly_chart(fig, use_container_width=True)

        with details_col:

            st.markdown(
                '<div class="info-card">',
                unsafe_allow_html=True
            )

            st.subheader("Inventory Summary")

            st.metric(
                "Healthy Stock",
                dashboard.get("healthy_stock_products", 0)
            )

            st.metric(
                "Products Requiring Attention",
                dashboard.get("low_stock_products", 0)
            )

            st.caption(
                "Monitor low-stock products and plan replenishment."
            )

            st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# PRODUCTS
# ==========================================

elif page == "Products":

    heading(
        "Product Management",
        "Create, update and manage your inventory catalog."
    )

    # ADD PRODUCT - ADMIN ONLY

    if is_admin:

        section("Add New Product")

        with st.form("add_product_form"):

            col1, col2 = st.columns(2)

            with col1:
                product_name = st.text_input(
                    "Product Name",
                    placeholder="e.g. Wireless Mouse"
                )

            with col2:
                category = st.text_input(
                    "Category",
                    placeholder="e.g. Electronics"
                )

            col3, col4, col5 = st.columns(3)

            with col3:
                current_stock = st.number_input(
                    "Current Stock",
                    min_value=0,
                    step=1
                )

            with col4:
                unit_price = st.number_input(
                    "Unit Price (INR)",
                    min_value=0.01,
                    step=10.0
                )

            with col5:
                reorder_level = st.number_input(
                    "Reorder Level",
                    min_value=0,
                    step=1
                )

            submitted = st.form_submit_button(
                "Add Product",
                use_container_width=True
            )

            if submitted:

                if not product_name.strip() or not category.strip():
                    st.error("Product name and category are required.")

                else:

                    result = api_post(
                        "/products",
                        {
                            "product_name": product_name.strip(),
                            "category": category.strip(),
                            "current_stock": int(current_stock),
                            "unit_price": float(unit_price),
                            "reorder_level": int(reorder_level)
                        }
                    )

                    if result is not None:
                        st.success("Product added successfully!")
                        st.rerun()

    else:

        st.info(
            "You have Staff access. Product creation, editing "
            "and deletion are restricted to Admin users."
        )

    # EXISTING PRODUCTS

    section("Existing Products")

    products_response = api_get("/products")

    if products_response is not None:

        products = get_products_list(products_response)

        if products:

            products_df = pd.DataFrame(products)

            search = st.text_input(
                "Search Products",
                placeholder="Search by product name or category..."
            )

            if search:

                mask = products_df.astype(str).apply(
                    lambda column: column.str.contains(
                        search,
                        case=False,
                        na=False
                    )
                ).any(axis=1)

                products_df = products_df[mask]

            st.dataframe(
                products_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Showing {len(products_df)} matching products."
            )

            # EDIT AND DELETE - ADMIN ONLY

            if is_admin:

                st.divider()

                section("Manage Products")

                product_lookup = {
                    int(p["product_id"]): p
                    for p in products
                }

                selected_id = st.selectbox(
                    "Select Product to Manage",
                    options=list(product_lookup.keys()),
                    format_func=lambda pid: (
                        f'{product_lookup[pid]["product_name"]} '
                        f'(ID: {pid})'
                    ),
                    key="manage_product_selection"
                )

                selected_product = product_lookup[selected_id]

                # EDIT PRODUCT

                st.markdown("### Edit Product")

                with st.form("edit_product_form"):

                    edit_col1, edit_col2 = st.columns(2)

                    with edit_col1:
                        edit_name = st.text_input(
                            "Product Name",
                            value=selected_product["product_name"],
                            key=f"edit_name_{selected_id}"
                        )

                    with edit_col2:
                        edit_category = st.text_input(
                            "Category",
                            value=selected_product["category"],
                            key=f"edit_category_{selected_id}"
                        )

                    edit_col3, edit_col4, edit_col5 = st.columns(3)

                    with edit_col3:
                        edit_stock = st.number_input(
                            "Current Stock",
                            min_value=0,
                            value=int(selected_product["current_stock"]),
                            step=1,
                            key=f"edit_stock_{selected_id}"
                        )

                    with edit_col4:
                        edit_price = st.number_input(
                            "Unit Price (INR)",
                            min_value=0.01,
                            value=float(selected_product["unit_price"]),
                            step=10.0,
                            key=f"edit_price_{selected_id}"
                        )

                    with edit_col5:
                        edit_reorder = st.number_input(
                            "Reorder Level",
                            min_value=0,
                            value=int(selected_product["reorder_level"]),
                            step=1,
                            key=f"edit_reorder_{selected_id}"
                        )

                    update_submitted = st.form_submit_button(
                        "Update Product",
                        use_container_width=True
                    )

                    if update_submitted:

                        if not edit_name.strip() or not edit_category.strip():
                            st.error(
                                "Product name and category are required."
                            )

                        else:

                            try:
                                response = requests.put(
                                    f"{API_URL}/products/{selected_id}",
                                    json={
                                        "product_name": edit_name.strip(),
                                        "category": edit_category.strip(),
                                        "current_stock": int(edit_stock),
                                        "unit_price": float(edit_price),
                                        "reorder_level": int(edit_reorder)
                                    },
                                    headers=get_headers(),
                                    timeout=15
                                )

                                if response.status_code == 200:
                                    st.success(
                                        "Product updated successfully!"
                                    )
                                    st.rerun()

                                else:
                                    try:
                                        error_detail = response.json().get(
                                            "detail",
                                            response.text
                                        )
                                    except ValueError:
                                        error_detail = response.text

                                    st.error(
                                        f"Update failed: {error_detail}"
                                    )

                            except requests.RequestException as e:
                                st.error(f"API connection error: {e}")

                # DELETE PRODUCT

                st.markdown("### Delete Product")

                st.warning(
                    f'You are about to delete: '
                    f'{selected_product["product_name"]}'
                )

                with st.form("delete_product_form"):

                    confirm_delete = st.checkbox(
                        "I confirm that I want to permanently delete "
                        "this product."
                    )

                    delete_submitted = st.form_submit_button(
                        "Delete Product",
                        use_container_width=True
                    )

                    if delete_submitted:

                        if not confirm_delete:
                            st.error(
                                "Please confirm before deleting the product."
                            )

                        else:

                            try:
                                response = requests.delete(
                                    f"{API_URL}/products/{selected_id}",
                                    headers=get_headers(),
                                    timeout=15
                                )

                                if response.status_code == 200:
                                    st.success(
                                        "Product deleted successfully!"
                                    )
                                    st.rerun()

                                else:
                                    try:
                                        error_detail = response.json().get(
                                            "detail",
                                            response.text
                                        )
                                    except ValueError:
                                        error_detail = response.text

                                    st.error(
                                        f"Delete failed: {error_detail}"
                                    )

                            except requests.RequestException as e:
                                st.error(f"API connection error: {e}")

        else:
            st.info("No products available.")


# ==========================================
# RECORD SALES
# ==========================================

elif page == "Record Sales":

    heading(
        "Sales Management",
        "Record sales transactions and update inventory."
    )

    products_response = api_get("/products")

    if products_response is not None:

        products = get_products_list(products_response)

        if products:

            product_options = {
                f'{p["product_name"]} (ID: {p["product_id"]})': p
                for p in products
            }

            section("New Sales Transaction")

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
                        value=1
                    )

                else:

                    quantity_sold = 0
                    st.warning("This product is out of stock.")

                sale_price = st.number_input(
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

                    result = api_post(
                        "/sales",
                        {
                            "product_id": product["product_id"],
                            "quantity_sold": quantity_sold,
                            "unit_price": sale_price
                        }
                    )

                    if result is not None:

                        st.success(
                            "Sales transaction recorded successfully!"
                        )

                        st.json(result)
                        st.rerun()

        else:
            st.info("Add a product before recording sales.")


# ==========================================
# SALES ANALYTICS
# ==========================================

elif page == "Sales Analytics":

    heading(
        "Sales Analytics",
        "Monitor revenue, sales transactions and product performance."
    )

    analytics = api_get("/sales/analytics")
    sales_response = api_get("/sales")

    if analytics is not None and sales_response is not None:

        sales = sales_response.get("sales", [])

        # KPI CARDS

        section("Business Performance")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Revenue",
            f'₹{analytics.get("total_revenue", 0):,.2f}'
        )

        col2.metric(
            "Total Transactions",
            analytics.get("total_transactions", 0)
        )

        col3.metric(
            "Units Sold",
            analytics.get("total_units_sold", 0)
        )

        col4.metric(
            "Average Order Value",
            f'₹{analytics.get("average_order_value", 0):,.2f}'
        )

        st.divider()

        # SALES HISTORY

        section("Sales Transaction History")

        if sales:

            sales_df = pd.DataFrame(sales)

            if "sale_date" in sales_df.columns:
                sales_df["sale_date"] = pd.to_datetime(
                    sales_df["sale_date"],
                    errors="coerce"
                )

                sales_df = sales_df.sort_values(
                    "sale_date",
                    ascending=False
                )

            st.dataframe(
                sales_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Showing {len(sales_df)} sales transactions."
            )

            # SALES VISUALIZATION

            section("Sales Performance Analysis")

            chart_col1, chart_col2 = st.columns(2)

            # DAILY REVENUE CHART

            if (
                "sale_date" in sales_df.columns
                and "total_amount" in sales_df.columns
            ):

                sales_df["total_amount"] = pd.to_numeric(
                    sales_df["total_amount"],
                    errors="coerce"
                )

                daily_sales = (
                    sales_df.dropna(
                        subset=["sale_date", "total_amount"]
                    )
                    .assign(
                        sale_day=lambda df: (
                            df["sale_date"].dt.strftime("%Y-%m-%d")
                        )
                    )
                    .groupby("sale_day", as_index=False)["total_amount"]
                    .sum()
                    .sort_values("sale_day")
                )

                with chart_col1:

                    st.markdown("#### Daily Revenue")

                    if not daily_sales.empty:

                        if len(daily_sales) == 1:

                            revenue_chart = px.bar(
                                daily_sales,
                                x="sale_day",
                                y="total_amount",
                                text="total_amount",
                                title="Revenue for the Day",
                                labels={
                                    "sale_day": "Date",
                                    "total_amount": "Revenue (INR)"
                                }
                            )

                        else:

                            revenue_chart = px.line(
                                daily_sales,
                                x="sale_day",
                                y="total_amount",
                                markers=True,
                                title="Revenue Over Time",
                                labels={
                                    "sale_day": "Date",
                                    "total_amount": "Revenue (INR)"
                                }
                            )

                        revenue_chart.update_layout(
                            xaxis_title="Date",
                            yaxis_title="Revenue (INR)",
                            hovermode="x unified"
                        )
                        revenue_chart.update_xaxes(
                            type="category",
                            title="Date"
                        )
                        st.plotly_chart(
                            revenue_chart,
                            use_container_width=True
                        )

            # PRODUCT-WISE SALES CHART

            if (
                "product_name" in sales_df.columns
                and "quantity_sold" in sales_df.columns
            ):

                product_sales = (
                    sales_df.groupby(
                        "product_name",
                        as_index=False
                    )["quantity_sold"]
                    .sum()
                    .sort_values(
                        "quantity_sold",
                        ascending=False
                    )
                )

                with chart_col2:

                    st.markdown("#### Product-wise Sales")

                    if not product_sales.empty:

                        product_chart = px.bar(
                            product_sales,
                            x="product_name",
                            y="quantity_sold",
                            title="Units Sold by Product",
                            labels={
                                "product_name": "Product Name",
                                "quantity_sold": "Units Sold"
                            },
                            text="quantity_sold"
                        )

                        product_chart.update_layout(
                            xaxis_title="Product Name",
                            yaxis_title="Units Sold"
                        )

                        st.plotly_chart(
                            product_chart,
                            use_container_width=True
                        )

            elif "quantity_sold" in sales_df.columns:

                st.warning(
                    "Product names are missing from the sales API response. "
                    "Check the GET /sales endpoint in your backend."
                )

        else:

            st.info(
                "No sales transactions available yet. "
                "Record a sale to populate your analytics dashboard."
            )

    else:

        st.error(
            "Unable to load sales analytics. "
            "Check your backend connection and login session."
        )


# ==========================================
# DEMAND FORECAST
# ==========================================

elif page == "Demand Forecast":

    heading(
        "AI Demand Forecasting",
        "Generate future demand predictions using machine learning."
    )

    section("Forecast Configuration")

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
                "Forecast Period",
                min_value=1,
                max_value=30,
                value=7
            )

        generate = st.button(
            "Generate Forecast",
            type="primary",
            use_container_width=True
        )

    if generate:

        if not product_name.strip():

            st.error("Enter a valid product name.")

        else:

            with st.spinner("Generating demand predictions..."):

                forecast = api_post(
                    "/forecast/demand",
                    {
                        "product_name": product_name.strip(),
                        "last_sales": last_sales,
                        "days": days
                    },
                    timeout=30
                )

            if forecast is not None:

                section("Forecast Results")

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
                    title="Predicted Demand Trend"
                )

                fig.update_traces(
                    line_color="#2457D6",
                    marker_size=9
                )

                fig.update_layout(
                    template="plotly_white",
                    height=400,
                    xaxis_title="Date",
                    yaxis_title="Predicted Units"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                section("Daily Predictions")

                st.dataframe(
                    forecast_df,
                    use_container_width=True,
                    hide_index=True
                )

                st.info(
                    "Forecasts are experimental and based on a small "
                    "synthetic dataset. They are intended for demonstration."
                )



# ==========================================
# REORDER RECOMMENDATIONS
# ==========================================

elif page == "Reorder Recommendations":

    heading(
        "Smart Reorder Recommendations",
        "Identify inventory requirements and plan replenishment."
    )

    products_response = api_get("/products")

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

            col1, col2 = st.columns(2)

            col1.metric(
                "Current Stock",
                f'{product["current_stock"]} units'
            )

            col2.metric(
                "Reorder Threshold",
                f'{product["reorder_level"]} units'
            )

            if st.button(
                "Calculate Recommendation",
                type="primary"
            ):

                with st.spinner(
                    "Analyzing sales history and calculating reorder requirements..."
                ):

                    recommendation = api_get(
                        f'/products/{product["product_id"]}/reorder-recommendation'
                    )

                if recommendation:

                    section("Recommendation Results")

                    st.caption(
                        f'Recommendation Type: {recommendation["recommendation_type"]}'
                    )

                    # Sales and demand metrics
                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Units Sold (Last 7 Days)",
                        recommendation["total_units_sold_last_7_days"]
                    )

                    col2.metric(
                        "Average Daily Sales",
                        recommendation["average_daily_sales"]
                    )

                    col3.metric(
                        "Predicted Demand",
                        f'{recommendation["predicted_demand"]} units'
                    )

                    # Stock planning metrics
                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Current Stock",
                        f'{recommendation["current_stock"]} units'
                    )

                    col2.metric(
                        "Safety Stock",
                        f'{recommendation["safety_stock"]} units'
                    )

                    col3.metric(
                        "Target Stock",
                        f'{recommendation["target_stock"]} units'
                    )

                    st.divider()

                    reorder_quantity = recommendation[
                        "recommended_reorder_quantity"
                    ]

                    if reorder_quantity > 0:

                        st.warning(
                            f'REORDER REQUIRED: Order {reorder_quantity} units '
                            f'of {recommendation["product_name"]}.'
                        )

                    else:

                        st.success(
                            "Stock is sufficient. No replenishment is required."
                        )

                    st.metric(
                        "Recommended Reorder Quantity",
                        f"{reorder_quantity} units"
                    )

                    with st.expander("View Recommendation Details"):

                        st.json(recommendation)

        else:

            st.info(
                "Add products before generating recommendations."
            )



