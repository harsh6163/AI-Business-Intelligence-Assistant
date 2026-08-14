"""
Insight Engine
NexusBI AI

Generates instant business insights from the dataset
without using AI APIs.
"""

import pandas as pd


class InsightEngine:

    def __init__(self, df: pd.DataFrame):

        self.df = df.copy()

    # ==========================================================
    # Find Column
    # ==========================================================

    def find_column(self, keywords):

        for keyword in keywords:

            for col in self.df.columns:

                if keyword.lower() in col.lower():

                    return col

        return None

    # ==========================================================
    # Revenue Insight
    # ==========================================================

    def revenue_insight(self):

        sales = self.find_column(

            [
                "sales",
                "revenue",
                "amount",
                "income"
            ]
        )

        if sales is None:

            return None

        revenue = self.df[sales].sum()

        return f"💰 Total Revenue: ${revenue:,.2f}"

    # ==========================================================
    # Profit Insight
    # ==========================================================

    def profit_insight(self):

        profit = self.find_column(

            [
                "profit",
                "margin",
                "earning"
            ]
        )

        if profit is None:

            return None

        value = self.df[profit].sum()

        return f"📈 Total Profit: ${value:,.2f}"

    # ==========================================================
    # Best Category
    # ==========================================================

    def best_category(self):

        category = self.find_column(

            [
                "category",
                "segment",
                "type"
            ]
        )

        sales = self.find_column(

            [
                "sales",
                "revenue",
                "amount"
            ]
        )

        if category is None or sales is None:

            return None

        top = (

            self.df

            .groupby(category)[sales]

            .sum()

            .idxmax()

        )

        value = (

            self.df

            .groupby(category)[sales]

            .sum()

            .max()

        )

        return f"🏆 Best Performing {category}: **{top}** (${value:,.2f})"

    # ==========================================================
    # Worst Category
    # ==========================================================

    def worst_category(self):

        category = self.find_column(

            [
                "category",
                "segment",
                "type"
            ]
        )

        sales = self.find_column(

            [
                "sales",
                "revenue",
                "amount"
            ]
        )

        if category is None or sales is None:

            return None

        bottom = (

            self.df

            .groupby(category)[sales]

            .sum()

            .idxmin()

        )

        value = (

            self.df

            .groupby(category)[sales]

            .sum()

            .min()

        )

        return f"📉 Lowest Performing {category}: **{bottom}** (${value:,.2f})"

    # ==========================================================
    # Missing Values
    # ==========================================================

    def missing_values(self):

        missing = self.df.isna().sum().sum()

        return f"⚠ Missing Values: {missing}"

    # ==========================================================
    # Duplicate Rows
    # ==========================================================

    def duplicate_rows(self):

        duplicates = self.df.duplicated().sum()

        return f"📄 Duplicate Rows: {duplicates}"

    # ==========================================================
    # Dataset Shape
    # ==========================================================

    def dataset_info(self):

        rows, cols = self.df.shape

        return f"📊 Dataset contains **{rows:,} rows** and **{cols} columns**."

    # ==========================================================
    # Numeric Columns
    # ==========================================================

    def numeric_summary(self):

        numeric = len(

            self.df.select_dtypes(

                include="number"

            ).columns

        )

        return f"🔢 Numeric Columns: {numeric}"

    # ==========================================================
    # All Insights
    # ==========================================================

    def get_insights(self):

        insights = [

            self.dataset_info(),

            self.numeric_summary(),

            self.revenue_insight(),

            self.profit_insight(),

            self.best_category(),

            self.worst_category(),

            self.missing_values(),

            self.duplicate_rows()

        ]

        return [

            item

            for item in insights

            if item is not None

        ]