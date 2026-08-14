"""
Chart Builder
NexusBI AI
Professional Chart Engine
"""

import pandas as pd
import plotly.express as px


class ChartBuilder:

    def __init__(self, df):

        self.df = df.copy()

    # ==========================================================
    # Numeric Columns
    # ==========================================================

    def numeric_columns(self):

        return self.df.select_dtypes(
            include="number"
        ).columns.tolist()

    # ==========================================================
    # Categorical Columns
    # ==========================================================

    def categorical_columns(self):

        return self.df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()

    # ==========================================================
    # Aggregate Data
    # ==========================================================

    def aggregate(self, category, value, agg="sum"):

        temp = (
            self.df
            .groupby(category)[value]
            .agg(agg)
            .reset_index()
        )

        return temp

    # ==========================================================
    # Bar Chart
    # ==========================================================

    def bar_chart(self, category, value):

        temp = self.aggregate(category, value)

        fig = px.bar(

            temp,

            x=category,

            y=value,

            text_auto=".2s",

            template="plotly_white"

        )

        fig.update_layout(

            height=450,

            title=f"{value} by {category}"

        )

        return fig

    # ==========================================================
    # Horizontal Bar
    # ==========================================================

    def horizontal_bar(self, category, value):

        temp = self.aggregate(category, value)

        temp = temp.sort_values(
            value,
            ascending=True
        )

        fig = px.bar(

            temp,

            y=category,

            x=value,

            orientation="h",

            text_auto=".2s",

            template="plotly_white"

        )

        fig.update_layout(

            height=500

        )

        return fig

    # ==========================================================
    # Pie Chart
    # ==========================================================

    def pie_chart(self, category, value):

        temp = self.aggregate(category, value)

        fig = px.pie(

            temp,

            names=category,

            values=value,

            hole=0.45

        )

        return fig

    # ==========================================================
    # Line Chart
    # ==========================================================

    def line_chart(self, x, y):

        fig = px.line(

            self.df,

            x=x,

            y=y,

            markers=True,

            template="plotly_white"

        )

        return fig

    # ==========================================================
    # Time Series
    # ==========================================================

    def time_series(self, date_col, value_col):

        temp = self.df.copy()

        temp[date_col] = pd.to_datetime(

            temp[date_col],

            errors="coerce"

        )

        temp = (

            temp

            .groupby(date_col)[value_col]

            .sum()

            .reset_index()

        )

        fig = px.line(

            temp,

            x=date_col,

            y=value_col,

            markers=True,

            template="plotly_white"

        )

        return fig

    # ==========================================================
    # Scatter
    # ==========================================================

    def scatter_chart(

        self,

        x,

        y,

        color=None

    ):

        fig = px.scatter(

            self.df,

            x=x,

            y=y,

            color=color,

            template="plotly_white"

        )

        return fig

    # ==========================================================
    # Histogram
    # ==========================================================

    def histogram(self, column):

        fig = px.histogram(

            self.df,

            x=column,

            nbins=30,

            template="plotly_white"

        )

        return fig

    # ==========================================================
    # Box Plot
    # ==========================================================

    def box_plot(self, category, value):

        fig = px.box(

            self.df,

            x=category,

            y=value,

            template="plotly_white"

        )

        return fig

    # ==========================================================
    # Correlation Heatmap
    # ==========================================================

    def correlation_heatmap(self):

        corr = (

            self.df

            .select_dtypes(include="number")

            .corr()

        )

        fig = px.imshow(

            corr,

            text_auto=True,

            color_continuous_scale="RdBu_r",

            aspect="auto"

        )

        return fig

    # ==========================================================
    # Treemap
    # ==========================================================

    def treemap(self, category, value):

        temp = self.aggregate(category, value)

        fig = px.treemap(

            temp,

            path=[category],

            values=value

        )

        return fig

    # ==========================================================
    # Sunburst
    # ==========================================================

    def sunburst(self, category, value):

        temp = self.aggregate(category, value)

        fig = px.sunburst(

            temp,

            path=[category],

            values=value

        )

        return fig

    # ==========================================================
    # Top N
    # ==========================================================

    def top_n(

        self,

        category,

        value,

        n=10

    ):

        temp = (

            self.aggregate(category, value)

            .sort_values(

                value,

                ascending=False

            )

            .head(n)

        )

        fig = px.bar(

            temp,

            x=category,

            y=value,

            text_auto=".2s",

            template="plotly_white"

        )

        return fig

    # ==========================================================
    # Bottom N
    # ==========================================================

    def bottom_n(

        self,

        category,

        value,

        n=10

    ):

        temp = (

            self.aggregate(category, value)

            .sort_values(value)

            .head(n)

        )

        fig = px.bar(

            temp,

            x=category,

            y=value,

            text_auto=".2s",

            template="plotly_white"

        )

        return fig