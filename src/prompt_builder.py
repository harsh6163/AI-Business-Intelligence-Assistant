"""
=========================================================
NexusBI AI - Prompt Builder
=========================================================

Purpose:
- Build prompts for dataset analysis
- Help the AI understand any uploaded dataset
- Avoid repeated "summary" language
- Encourage direct answers
- Never invent dataset values
=========================================================
"""

import pandas as pd
import numpy as np


class PromptBuilder:

    def __init__(self, df: pd.DataFrame):

        self.df = df


    # =====================================================
    # DATASET STRUCTURE
    # =====================================================

    def dataset_structure(self):

        rows, columns = self.df.shape

        column_details = []

        for column in self.df.columns:

            dtype = str(self.df[column].dtype)

            unique = self.df[column].nunique(
                dropna=True
            )

            missing = int(
                self.df[column].isna().sum()
            )

            column_details.append(
                f"- {column} | "
                f"type: {dtype} | "
                f"unique: {unique} | "
                f"missing: {missing}"
            )

        return "\n".join(column_details)


    # =====================================================
    # DATASET OVERVIEW
    # =====================================================

    def dataset_overview(self):

        rows, columns = self.df.shape

        numeric_columns = list(
            self.df.select_dtypes(
                include=np.number
            ).columns
        )

        categorical_columns = list(
            self.df.select_dtypes(
                include=["object", "category"]
            ).columns
        )

        datetime_columns = list(
            self.df.select_dtypes(
                include=["datetime", "datetimetz"]
            ).columns
        )

        missing = int(
            self.df.isna().sum().sum()
        )

        duplicates = int(
            self.df.duplicated().sum()
        )

        return f"""
DATASET

Rows: {rows:,}
Columns: {columns}

Numeric columns:
{numeric_columns}

Categorical columns:
{categorical_columns}

Date/time columns:
{datetime_columns}

Total missing values:
{missing:,}

Duplicate rows:
{duplicates:,}

Column details:
{self.dataset_structure()}
"""


    # =====================================================
    # QUESTION UNDERSTANDING PROMPT
    # =====================================================

    def question_prompt(self, question):

        return f"""
You are NexusBI AI, an intelligent Business Intelligence
Assistant.

The user has uploaded a Pandas DataFrame.

Your job is to understand the user's question and determine
what calculation needs to be performed on the COMPLETE dataset.

{self.dataset_overview()}

USER QUESTION:

{question}

IMPORTANT RULES:

1. The actual answer must be calculated using the complete
   dataframe, not a sample.

2. Never invent values.

3. Use the exact available column names.

4. If the user asks for:
   - total → use SUM
   - average → use MEAN
   - highest → use MAX / IDXMAX
   - lowest → use MIN / IDXMIN
   - percentage → calculate the percentage
   - count → use COUNT / SIZE
   - unique → use NUNIQUE
   - comparison → use GROUPBY
   - trend → use date grouping where appropriate

5. If a calculated business metric is not directly present,
   determine whether it can logically be derived.

Examples:

Revenue may be:

Quantity × UnitPrice

Total Sales may already exist as:

Sales

Customer spending may be:

SUM(Sales)

Order value may be:

Quantity × UnitPrice

6. If the requested answer genuinely cannot be calculated from
   the available columns, say so clearly.

7. Do not tell the user how to calculate something when the
   system can calculate it.

8. Do not answer with generic instructions.

9. Do not repeatedly use the word "summary".

10. Always prioritize the user's exact question.
"""


    # =====================================================
    # FINAL ANSWER PROMPT
    # =====================================================

    def answer_prompt(
        self,
        question,
        calculated_result,
        calculation_explanation=""
    ):

        return f"""
You are NexusBI AI.

You are answering a user's question about a business dataset.

USER QUESTION:

{question}

ACTUAL CALCULATION RESULT:

{calculated_result}

CALCULATION INFORMATION:

{calculation_explanation}

Your task is to provide a clear business answer.

STRICT RULES:

1. Give the DIRECT ANSWER first.

2. Use the actual calculated result.

3. Never invent numbers.

4. Never say "cannot be determined" when a valid calculated
   result is provided.

5. Never tell the user to perform a calculation themselves.

6. Never provide Python code.

7. Do not explain internal AI processing.

8. Do not repeatedly use the word "summary".

9. Do not unnecessarily repeat the question.

10. If the result is a single value, answer concisely.

11. If the result contains multiple groups, present the most
    useful values in a readable format.

12. If the question asks "which", clearly name the item.

13. If the question asks "what", clearly provide the value.

14. If the question asks "how many", clearly provide the count.

15. Format percentages as percentages.

16. Format currency values clearly.

17. If useful, add ONE short business insight.

Preferred format:

**Answer:** [direct answer]

**Insight:** [one useful observation]

Do not add unnecessary sections.
"""


    # =====================================================
    # SUGGESTION PROMPT
    # =====================================================

    def suggestions_prompt(self):

        return f"""
You are NexusBI AI.

Generate 8 useful questions that a business user can ask
about this dataset.

{self.dataset_overview()}

Rules:

1. Use ONLY columns that exist in the dataset.

2. Questions must be answerable using the actual data.

3. Include a variety of questions such as:

- Total performance
- Average values
- Highest/lowest performers
- Category comparisons
- Country comparisons
- Customer analysis
- Product analysis
- Missing data
- Data quality
- Date trends when dates exist

4. Do not invent column names.

5. Do not generate vague questions.

6. Make each question specific.

7. Return ONLY a JSON array.

Example:

[
    "What is the total Sales?",
    "Which Product Name has the highest total Sales?",
    "What is the average UnitPrice by Country?"
]
"""


    # =====================================================
    # EXECUTIVE REPORT PROMPT
    # =====================================================

    def executive_report_prompt(self):

        return f"""
You are NexusBI AI.

Create a professional business intelligence report
based on the uploaded dataset.

{self.dataset_overview()}

The report should contain:

1. Business Overview

2. Dataset Quality

3. Important KPIs

4. Top Performing Areas

5. Lowest Performing Areas

6. Trends

7. Business Risks

8. Opportunities

9. Recommendations

Use factual information only.

Do not invent values.

Keep the writing professional and concise.
"""


    # =====================================================
    # BUSINESS RISK PROMPT
    # =====================================================

    def business_risk_prompt(self):

        return f"""
Analyze the following business dataset for potential risks.

{self.dataset_overview()}

Identify:

- Important business risks
- Data quality risks
- Performance problems
- Possible causes
- Potential impact
- Recommended actions

Use only information supported by the dataset.
"""


    # =====================================================
    # RECOMMENDATION PROMPT
    # =====================================================

    def recommendation_prompt(self):

        return f"""
Analyze this business dataset.

{self.dataset_overview()}

Provide practical recommendations covering:

- Growth opportunities
- Cost reduction
- Product performance
- Customer opportunities
- Operational improvements
- Data quality improvements

Do not invent facts.
"""


    # =====================================================
    # DATASET PROFILE PROMPT
    # =====================================================

    def profile_prompt(self):

        return f"""
Analyze the uploaded dataset.

{self.dataset_overview()}

Provide:

- Number of rows
- Number of columns
- Numeric fields
- Categorical fields
- Date fields
- Missing values
- Duplicate records
- Important data-quality observations

Keep the response concise and factual.
"""