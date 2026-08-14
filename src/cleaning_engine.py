"""
Cleaning Engine
NexusBI AI
"""

import pandas as pd
import numpy as np


class CleaningEngine:

    def __init__(self, df):

        self.df = df.copy()

    # ==========================================================
    # DATASET SUMMARY
    # ==========================================================

    def dataset_summary(self):

        rows, cols = self.df.shape

        memory = self.df.memory_usage(deep=True).sum() / 1024**2

        return {

            "Rows": rows,

            "Columns": cols,

            "Missing Values": int(self.df.isna().sum().sum()),

            "Duplicate Rows": int(self.df.duplicated().sum()),

            "Memory (MB)": round(memory, 2)

        }

    # ==========================================================
    # COLUMN SUMMARY
    # ==========================================================

    def column_summary(self):

        return pd.DataFrame({

            "Column": self.df.columns,

            "Data Type": self.df.dtypes.astype(str),

            "Missing": self.df.isna().sum(),

            "Unique Values": self.df.nunique()

        })

    # ==========================================================
    # MISSING VALUE REPORT
    # ==========================================================

    def missing_report(self):

        report = pd.DataFrame({

            "Column": self.df.columns,

            "Missing Values": self.df.isna().sum(),

            "Percentage":

            (

                self.df.isna().sum()

                / len(self.df)

                * 100

            ).round(2)

        })

        return report.sort_values(

            "Missing Values",

            ascending=False

        )

    # ==========================================================
    # FILL NUMERIC VALUES
    # ==========================================================

    def fill_numeric(self, method="mean"):

        numeric = self.df.select_dtypes(

            include=np.number

        ).columns

        for col in numeric:

            if self.df[col].isna().sum() == 0:

                continue

            if method == "mean":

                self.df[col] = self.df[col].fillna(

                    self.df[col].mean()

                )

            elif method == "median":

                self.df[col] = self.df[col].fillna(

                    self.df[col].median()

                )

            elif method == "zero":

                self.df[col] = self.df[col].fillna(0)

        return self.df

    # ==========================================================
    # FILL CATEGORICAL VALUES
    # ==========================================================

    def fill_categorical(

        self,

        method="mode"

    ):

        categorical = self.df.select_dtypes(

            exclude=np.number

        ).columns

        for col in categorical:

            if self.df[col].isna().sum() == 0:

                continue

            if method == "mode":

                mode = self.df[col].mode()

                if len(mode):

                    self.df[col] = self.df[col].fillna(

                        mode[0]

                    )

            elif method == "unknown":

                self.df[col] = self.df[col].fillna(

                    "Unknown"

                )

        return self.df

    # ==========================================================
    # CUSTOM VALUE
    # ==========================================================

    def fill_custom(

        self,

        column,

        value

    ):

        self.df[column] = self.df[column].fillna(value)

        return self.df

    # ==========================================================
    # DROP MISSING ROWS
    # ==========================================================

    def drop_missing_rows(self):

        before = len(self.df)

        self.df = self.df.dropna()

        removed = before - len(self.df)

        return self.df, removed

    # ==========================================================
    # DROP MISSING COLUMNS
    # ==========================================================

    def drop_missing_columns(self):

        before = len(self.df.columns)

        self.df = self.df.dropna(

            axis=1

        )

        removed = before - len(self.df.columns)

        return self.df, removed

        # ==========================================================
    # REMOVE DUPLICATES
    # ==========================================================

    def remove_duplicates(self):

        before = len(self.df)

        self.df = self.df.drop_duplicates()

        removed = before - len(self.df)

        return self.df, removed

    # ==========================================================
    # CONVERT DATA TYPE
    # ==========================================================

    def convert_dtype(self, column, dtype):

        try:

            if dtype == "int":

                self.df[column] = self.df[column].astype(int)

            elif dtype == "float":

                self.df[column] = self.df[column].astype(float)

            elif dtype == "string":

                self.df[column] = self.df[column].astype(str)

            elif dtype == "category":

                self.df[column] = self.df[column].astype("category")

            elif dtype == "datetime":

                self.df[column] = pd.to_datetime(
                    self.df[column],
                    errors="coerce"
                )

            return True

        except Exception:

            return False

    # ==========================================================
    # DETECT DATE COLUMNS
    # ==========================================================

    def detect_date_columns(self):

        dates = []

        for col in self.df.columns:

            try:

                converted = pd.to_datetime(
                    self.df[col],
                    errors="coerce"
                )

                if converted.notna().sum() > len(self.df) * 0.8:

                    dates.append(col)

            except Exception:

                pass

        return dates

    # ==========================================================
    # NUMERIC COLUMNS
    # ==========================================================

    def numeric_columns(self):

        return list(

            self.df.select_dtypes(

                include=np.number

            ).columns

        )

    # ==========================================================
    # CATEGORICAL COLUMNS
    # ==========================================================

    def categorical_columns(self):

        return list(

            self.df.select_dtypes(

                exclude=np.number

            ).columns

        )

    # ==========================================================
    # DETECT OUTLIERS (IQR)
    # ==========================================================

    def detect_outliers(self, column):

        if column not in self.numeric_columns():

            return pd.DataFrame()

        q1 = self.df[column].quantile(0.25)

        q3 = self.df[column].quantile(0.75)

        iqr = q3 - q1

        lower = q1 - 1.5 * iqr

        upper = q3 + 1.5 * iqr

        outliers = self.df[

            (self.df[column] < lower)

            |

            (self.df[column] > upper)

        ]

        return outliers

    # ==========================================================
    # REMOVE OUTLIERS
    # ==========================================================

    def remove_outliers(self, column):

        if column not in self.numeric_columns():

            return self.df, 0

        q1 = self.df[column].quantile(0.25)

        q3 = self.df[column].quantile(0.75)

        iqr = q3 - q1

        lower = q1 - 1.5 * iqr

        upper = q3 + 1.5 * iqr

        before = len(self.df)

        self.df = self.df[

            (self.df[column] >= lower)

            &

            (self.df[column] <= upper)

        ]

        removed = before - len(self.df)

        return self.df, removed

        # ==========================================================
    # RENAME COLUMN
    # ==========================================================

    def rename_column(self, old_name, new_name):

        if old_name in self.df.columns:

            self.df.rename(

                columns={old_name: new_name},

                inplace=True

            )

        return self.df


    # ==========================================================
    # DROP COLUMNS
    # ==========================================================

    def drop_columns(self, columns):

        self.df.drop(

            columns=columns,

            errors="ignore",

            inplace=True

        )

        return self.df


    # ==========================================================
    # KEEP ONLY SELECTED COLUMNS
    # ==========================================================

    def keep_columns(self, columns):

        self.df = self.df[columns]

        return self.df


    # ==========================================================
    # TEXT CLEANING
    # ==========================================================

    def clean_text(

        self,

        column,

        method="strip"

    ):

        if column not in self.df.columns:

            return self.df

        self.df[column] = self.df[column].astype(str)

        if method == "strip":

            self.df[column] = self.df[column].str.strip()

        elif method == "lower":

            self.df[column] = self.df[column].str.lower()

        elif method == "upper":

            self.df[column] = self.df[column].str.upper()

        elif method == "title":

            self.df[column] = self.df[column].str.title()

        return self.df


    # ==========================================================
    # RESET INDEX
    # ==========================================================

    def reset_index(self):

        self.df.reset_index(

            drop=True,

            inplace=True

        )

        return self.df


    # ==========================================================
    # GET DATAFRAME
    # ==========================================================

    def get_dataframe(self):

        return self.df.copy()


    # ==========================================================
    # EXPORT CSV
    # ==========================================================

    def to_csv(self):

        return self.df.to_csv(

            index=False

        ).encode("utf-8")


    # ==========================================================
    # EXPORT EXCEL
    # ==========================================================

    def to_excel(self):

        from io import BytesIO

        output = BytesIO()

        with pd.ExcelWriter(

            output,

            engine="openpyxl"

        ) as writer:

            self.df.to_excel(

                writer,

                index=False

            )

        output.seek(0)

        return output.getvalue()


    # ==========================================================
    # RESTORE ORIGINAL DATASET
    # ==========================================================

    def restore(self, original_df):

        self.df = original_df.copy()

        return self.df