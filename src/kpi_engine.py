"""
KPI Engine
NexusBI AI
"""

import pandas as pd


class KPIEngine:

    def __init__(self, df: pd.DataFrame):

        self.df = df.copy()

    # ==========================================================
    # Find Column
    # ==========================================================

    def find_column(self, keywords):

        columns = list(self.df.columns)

        # Exact match first
        for keyword in keywords:

            for col in columns:

                if col.strip().lower() == keyword.lower():

                    return col

        # Partial match
        for keyword in keywords:

            for col in columns:

                if keyword.lower() in col.lower():

                    return col

        return None

    # ==========================================================
    # Safe Numeric Series
    # ==========================================================

    def get_numeric(self, column):

        if column is None:

            return None

        try:

            return pd.to_numeric(
                self.df[column],
                errors="coerce"
            )

        except Exception:

            return None

    # ==========================================================
    # Revenue Column
    # ==========================================================

    def revenue_column(self):

        return self.find_column([

            "sales",

            "revenue",

            "amount",

            "total sales",

            "sales amount",

            "income",

            "price"

        ])

    # ==========================================================
    # Profit Column
    # ==========================================================

    def profit_column(self):

        return self.find_column([

            "profit",

            "net profit",

            "margin",

            "earning"

        ])

    # ==========================================================
    # Quantity Column
    # ==========================================================

    def quantity_column(self):

        return self.find_column([

            "quantity",

            "qty",

            "units"

        ])

    # ==========================================================
    # Customer Column
    # ==========================================================

    def customer_column(self):

        return self.find_column([

            "customer",

            "customer id",

            "customer name",

            "client"

        ])

    # ==========================================================
    # Order Column
    # ==========================================================

    def order_column(self):

        return self.find_column([

            "order id",

            "order",

            "invoice",

            "transaction"

        ])

    # ==========================================================
    # Total Revenue
    # ==========================================================

    def total_revenue(self):

        col = self.revenue_column()

        series = self.get_numeric(col)

        if series is None:

            return None

        return round(series.sum(), 2)

    # ==========================================================
    # Total Profit
    # ==========================================================

    def total_profit(self):

        col = self.profit_column()

        series = self.get_numeric(col)

        if series is None:

            return None

        return round(series.sum(), 2)

    # ==========================================================
    # Total Quantity
    # ==========================================================

    def total_quantity(self):

        col = self.quantity_column()

        series = self.get_numeric(col)

        if series is None:

            return None

        return int(series.sum())

    # ==========================================================
    # Orders
    # ==========================================================

    def total_orders(self):

        col = self.order_column()

        if col:

            return int(self.df[col].nunique())

        return len(self.df)

    # ==========================================================
    # Customers
    # ==========================================================

    def total_customers(self):

        col = self.customer_column()

        if col:

            return int(self.df[col].nunique())

        return None

    # ==========================================================
    # Profit Margin
    # ==========================================================

    def profit_margin(self):

        revenue = self.total_revenue()

        profit = self.total_profit()

        if revenue in [None, 0]:

            return None

        if profit is None:

            return None

        return round((profit / revenue) * 100, 2)

    # ==========================================================
    # Average Order Value
    # ==========================================================

    def average_order_value(self):

        revenue = self.total_revenue()

        orders = self.total_orders()

        if revenue is None or orders == 0:

            return None

        return round(revenue / orders, 2)

    # ==========================================================
    # Missing Values
    # ==========================================================

    def missing_values(self):

        return int(self.df.isna().sum().sum())

    # ==========================================================
    # Duplicate Rows
    # ==========================================================

    def duplicate_rows(self):

        return int(self.df.duplicated().sum())

    # ==========================================================
    # Dataset Shape
    # ==========================================================

    def dataset_shape(self):

        return self.df.shape

    # ==========================================================
    # All KPIs
    # ==========================================================

    def get_kpis(self):

        return {

            "Revenue": self.total_revenue(),

            "Profit": self.total_profit(),

            "Orders": self.total_orders(),

            "Customers": self.total_customers(),

            "Quantity": self.total_quantity(),

            "Margin %": self.profit_margin()

        }