"""
=========================================================
NexusBI AI Engine
AI Business Intelligence Assistant
=========================================================

Core architecture:

User Question
      ↓
LLM understands question
      ↓
Generate Pandas calculation
      ↓
Execute on COMPLETE dataframe
      ↓
Actual result
      ↓
LLM converts result into clear answer

The LLM NEVER invents dataset results.
=========================================================
"""

import os
import re
import json
import pandas as pd
import numpy as np

from dotenv import load_dotenv

try:
    from groq import Groq
except ImportError:
    Groq = None

from src.prompt_builder import PromptBuilder


load_dotenv()


# =========================================================
# AI ENGINE
# =========================================================

class AIEngine:

    def __init__(self):

        self.api_key = os.getenv(
            "GROQ_API_KEY"
        )

        self.model = os.getenv(
            "GROQ_MODEL",
            "llama-3.3-70b-versatile"
        )

        self.client = None

        if Groq is not None and self.api_key:

            try:

                self.client = Groq(
                    api_key=self.api_key
                )

            except Exception:

                self.client = None


    # =====================================================
    # CHECK AI
    # =====================================================

    def is_available(self):

        return self.client is not None


    # =====================================================
    # COLUMN INFORMATION
    # =====================================================

    def _column_information(self, df):

        information = []

        for column in df.columns:

            series = df[column]

            information.append(
                f"- {column} | "
                f"dtype={series.dtype} | "
                f"unique={series.nunique(dropna=True)} | "
                f"missing={series.isna().sum()}"
            )

        return "\n".join(information)


    # =====================================================
    # GENERATE PANDAS CODE
    # =====================================================

    def _generate_calculation_code(
        self,
        df,
        question
    ):

        if not self.client:

            return None


        prompt = f"""
You are the calculation engine of NexusBI AI.

The Pandas DataFrame is called:

df

You MUST calculate the user's answer using the COMPLETE
DataFrame.

DATASET:

Rows:
{len(df):,}

Columns:
{list(df.columns)}

COLUMN DETAILS:

{self._column_information(df)}

USER QUESTION:

{question}

=========================================================
CALCULATION RULES
=========================================================

1. Use the actual dataframe named df.

2. Use ALL rows.

3. Never use df.head() for calculations.

4. Never use sample data.

5. Never invent values.

6. Use exact column names.

7. Handle missing values appropriately.

8. Convert dates when necessary.

9. For grouped questions use groupby.

10. For averages use mean.

11. For totals use sum.

12. For highest/lowest use sorting or idxmax/idxmin.

13. For percentages calculate the actual percentage.

14. For counts use count/size.

15. For unique values use nunique.

16. For ranking questions sort the calculated result.

17. If Revenue does not exist but Quantity and UnitPrice
    exist, Revenue may be calculated as:

    df["Quantity"] * df["UnitPrice"]

18. If Sales exists, use Sales for sales-related questions.

19. If Profit exists, use Profit for profit-related questions.

20. If the requested metric can logically be derived from
    available columns, DERIVE IT.

21. Only return INSUFFICIENT_DATA if the question genuinely
    cannot be answered using the available columns.

=========================================================
OUTPUT
=========================================================

Return ONLY Python code.

The code MUST create:

RESULT = actual_result

EXPLANATION = "short explanation"

=========================================================
EXAMPLES
=========================================================

Question:

Which Product Name has the highest total Sales?

Code:

result = (
    df.groupby("Product Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
)

RESULT = result.head(1)

EXPLANATION = "Sales were grouped by Product Name and ranked from highest to lowest."

---------------------------------------------------------

Question:

What is the average UnitPrice by Country?

Code:

result = (
    df.groupby("Country")["UnitPrice"]
    .mean()
    .sort_values(ascending=False)
)

RESULT = result

EXPLANATION = "Average UnitPrice was calculated for each country."

---------------------------------------------------------

Question:

What percentage of invoices have missing CustomerID?

Code:

percentage = (
    df["CustomerID"].isna().mean() * 100
)

RESULT = percentage

EXPLANATION = "The percentage of invoices with missing CustomerID was calculated across the complete dataset."

---------------------------------------------------------

Question:

Which customer generated the highest revenue?

If Quantity and UnitPrice exist:

temp = df.copy()

temp["Revenue"] = (
    pd.to_numeric(temp["Quantity"], errors="coerce")
    *
    pd.to_numeric(temp["UnitPrice"], errors="coerce")
)

result = (
    temp.groupby("CustomerID")["Revenue"]
    .sum()
    .sort_values(ascending=False)
)

RESULT = result.head(1)

EXPLANATION = "Revenue was calculated as Quantity multiplied by UnitPrice and aggregated by CustomerID."

---------------------------------------------------------

If impossible:

RESULT = "INSUFFICIENT_DATA"

EXPLANATION = "The dataset does not contain enough information to answer this question."
"""

        try:

            response = self.client.chat.completions.create(

                model=self.model,

                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a precise Pandas calculation "
                            "engine. Return only executable Python."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                temperature=0,

                max_tokens=1800
            )

            code = response.choices[0].message.content

            return self._clean_code(code)

        except Exception:

            return None


    # =====================================================
    # CLEAN CODE
    # =====================================================

    def _clean_code(self, code):

        if not code:

            return None

        code = code.strip()

        code = re.sub(
            r"```python",
            "",
            code,
            flags=re.IGNORECASE
        )

        code = re.sub(
            r"```",
            "",
            code
        )

        return code.strip()


    # =====================================================
    # EXECUTE PANDAS
    # =====================================================

    def _execute_calculation(
        self,
        code,
        df
    ):

        if not code:

            return {
                "success": False,
                "result": None,
                "explanation": "",
                "error": "No calculation generated."
            }

        local_vars = {

            "df": df.copy(),

            "pd": pd,

            "np": np,

            "RESULT": None,

            "EXPLANATION": ""
        }

        safe_globals = {

            "__builtins__": {
                "len": len,
                "float": float,
                "int": int,
                "str": str,
                "round": round,
                "sum": sum,
                "min": min,
                "max": max,
                "abs": abs
            },

            "pd": pd,

            "np": np
        }

        try:

            exec(
                code,
                safe_globals,
                local_vars
            )

            result = local_vars.get(
                "RESULT"
            )

            explanation = local_vars.get(
                "EXPLANATION",
                ""
            )

            return {

                "success": True,

                "result": result,

                "explanation": explanation,

                "error": None
            }

        except Exception as e:

            return {

                "success": False,

                "result": None,

                "explanation": "",

                "error": str(e)
            }


    # =====================================================
    # RETRY FAILED CALCULATION
    # =====================================================

    def _retry_calculation(
        self,
        df,
        question,
        previous_code,
        error
    ):

        if not self.client:

            return None


        prompt = f"""
You are fixing a failed Pandas calculation.

DATAFRAME:

df

AVAILABLE COLUMNS:

{list(df.columns)}

USER QUESTION:

{question}

PREVIOUS CODE:

{previous_code}

ERROR:

{error}

Generate corrected Pandas code.

Rules:

- Use df.
- Use actual columns.
- Use complete dataset.
- Do not invent values.
- Derive metrics when logically possible.
- Return only Python code.

The code MUST create:

RESULT = actual_result

EXPLANATION = "short explanation"
"""

        try:

            response = self.client.chat.completions.create(

                model=self.model,

                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Fix Pandas analysis code. "
                            "Return only executable Python."
                        )
                    },

                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                temperature=0,

                max_tokens=1500
            )

            return self._clean_code(
                response.choices[0].message.content
            )

        except Exception:

            return None


    # =====================================================
    # FORMAT RESULT
    # =====================================================

    def _format_result(self, result):

        if result is None:

            return "No result."


        if isinstance(
            result,
            pd.DataFrame
        ):

            return result.to_string(
                index=False
            )


        if isinstance(
            result,
            pd.Series
        ):

            return result.to_string()


        if isinstance(
            result,
            dict
        ):

            return json.dumps(
                result,
                indent=2,
                default=str
            )


        if isinstance(
            result,
            (np.integer,)
        ):

            return str(
                int(result)
            )


        if isinstance(
            result,
            (np.floating,)
        ):

            return f"{float(result):,.4f}"


        if isinstance(
            result,
            float
        ):

            return f"{result:,.4f}"


        return str(result)


    # =====================================================
    # GENERATE FINAL ANSWER
    # =====================================================

    def _generate_final_answer(
        self,
        df,
        question,
        result,
        explanation,
        history=None
    ):

        if not self.client:

            return (
                "❌ GROQ API is not configured. "
                "Please check your GROQ_API_KEY."
            )


        if isinstance(result, str) and result == "INSUFFICIENT_DATA":

            return (
                "**Answer:** This question cannot be answered "
                "reliably from the available columns in the dataset."
            )


        formatted_result = self._format_result(
            result
        )


        history_text = ""

        if history:

            history_text = "\n".join(

                [
                    f"{item['role']}: {item['content']}"
                    for item in history[-6:]
                ]

            )


        prompt_builder = PromptBuilder(
            df
        )

        prompt = prompt_builder.answer_prompt(

            question=question,

            calculated_result=formatted_result,

            calculation_explanation=explanation
        )

        if history_text:

            prompt += f"""

Previous conversation:

{history_text}

Use the previous conversation only when it helps
understand the current question.
"""


        try:

            response = self.client.chat.completions.create(

                model=self.model,

                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are NexusBI AI. "
                            "You are a precise business analyst. "
                            "Answer using actual calculated results."
                        )
                    },

                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                temperature=0.1,

                max_tokens=1200
            )

            return response.choices[0].message.content

        except Exception as e:

            return (
                f"**Answer:** {formatted_result}\n\n"
                f"**Note:** {explanation}"
            )


    # =====================================================
    # MAIN ASK FUNCTION
    # =====================================================

    def ask(
        self,
        df,
        question,
        history=None
    ):

        if df is None:

            return (
                "⚠️ Please upload a dataset first."
            )


        if df.empty:

            return (
                "⚠️ The uploaded dataset is empty."
            )


        if not question or not question.strip():

            return (
                "⚠️ Please enter a question."
            )


        # -------------------------------------------------
        # Generate calculation
        # -------------------------------------------------

        code = self._generate_calculation_code(

            df=df,

            question=question
        )


        # -------------------------------------------------
        # Execute calculation
        # -------------------------------------------------

        calculation = self._execute_calculation(

            code=code,

            df=df
        )


        # -------------------------------------------------
        # Retry if failed
        # -------------------------------------------------

        if not calculation["success"]:

            retry_code = self._retry_calculation(

                df=df,

                question=question,

                previous_code=code,

                error=calculation["error"]
            )


            if retry_code:

                calculation = self._execute_calculation(

                    code=retry_code,

                    df=df
                )


        # -------------------------------------------------
        # Final failure
        # -------------------------------------------------

        if not calculation["success"]:

            return (
                "❌ I couldn't calculate that reliably from "
                "the uploaded dataset."
            )


        # -------------------------------------------------
        # Generate answer
        # -------------------------------------------------

        return self._generate_final_answer(

            df=df,

            question=question,

            result=calculation["result"],

            explanation=calculation["explanation"],

            history=history
        )


    # =====================================================
    # AI SUGGESTIONS
    # =====================================================

    def generate_suggestions(self, df):

        if not self.client:

            return []


        prompt_builder = PromptBuilder(
            df
        )

        prompt = prompt_builder.suggestions_prompt()


        try:

            response = self.client.chat.completions.create(

                model=self.model,

                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Generate useful dataset questions. "
                            "Return valid JSON only."
                        )
                    },

                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                temperature=0.3,

                max_tokens=1000
            )


            text = response.choices[0].message.content.strip()


            text = re.sub(
                r"```json",
                "",
                text,
                flags=re.IGNORECASE
            )

            text = re.sub(
                r"```",
                "",
                text
            ).strip()


            suggestions = json.loads(
                text
            )


            if isinstance(
                suggestions,
                list
            ):

                return [
                    str(question)
                    for question in suggestions[:8]
                ]


        except Exception:

            pass


        return []