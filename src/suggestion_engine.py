import pandas as pd


class SuggestionEngine:

    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.columns = [c.lower() for c in df.columns]

    def has(self, words):
        return any(any(word in col for word in words) for col in self.columns)

    def generate(self):

        suggestions = []

        # Always available
        suggestions.append("Summarize this dataset")
        suggestions.append("What are the key business insights?")

        # Sales
        if self.has(["sales", "revenue", "amount"]):
            suggestions.append("Which region generated the highest sales?")
            suggestions.append("Show the sales trend over time.")

        # Profit
        if self.has(["profit"]):
            suggestions.append("Which category generated the highest profit?")
            suggestions.append("Which products are least profitable?")

        # Region
        if self.has(["region", "state", "country", "city"]):
            suggestions.append("Compare performance across regions.")

        # Category
        if self.has(["category", "segment", "type"]):
            suggestions.append("Which category performs best?")

        # Customer
        if self.has(["customer", "client"]):
            suggestions.append("Who are the top customers?")
            suggestions.append("Which customers generate the most revenue?")

        # Product
        if self.has(["product", "item"]):
            suggestions.append("Which products should be discontinued?")
            suggestions.append("Which products are top performers?")

        # Date
        if self.has(["date", "month", "year", "time"]):
            suggestions.append("Show monthly trends.")
            suggestions.append("Identify seasonal patterns.")

        # HR
        if self.has(["salary"]):
            suggestions.append("Which department has the highest salary?")

        if self.has(["department"]):
            suggestions.append("Compare departments.")

        if self.has(["employee"]):
            suggestions.append("Analyze employee performance.")

        # Healthcare
        if self.has(["patient"]):
            suggestions.append("Analyze patient distribution.")

        if self.has(["disease"]):
            suggestions.append("Which disease is most common?")

        # Remove duplicates
        suggestions = list(dict.fromkeys(suggestions))

        return suggestions[:10]