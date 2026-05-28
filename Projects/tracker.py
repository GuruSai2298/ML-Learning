import pandas as pd
import matplotlib.pyplot as plt

# 1. Load the CSV file into a DataFrame
df = pd.read_csv('expenses.csv')


# 2. Calculate the totals and Group the expenses by 'Category' and sum the amounts
# We can selectthe 'Amount' column and use the .sum() function
total_spending = df['Amount'].sum()
# This is like creating a Pivot Table in Excel
category_totals = df.groupby('Category')['Amount'].sum()

print(f"Total Overall Spending: ${total_spending:.2f}")
print("\n--- Spending Breakdown by Category ---")
print(category_totals)

# 3. Generate the Visualization chart
plt.figure(figsize=(8, 8))

# Plot the category totals as a bar chart
# .index gives us the category names(Sports, Groceries), and .values gives us the total dollar amounts for each category
category_totals.plot(kind='bar', color='skyblue', edgecolor='black')

# Add title and labels to the chart
plt.title('Monthly Expenses by Category', fontsize=14, fontweight='bold')
plt.xlabel('Category', fontsize=12)
plt.ylabel('Total Spent($)', fontsize=12)

# Rotate the Category names on the bottom so they don't overlap
plt.xticks(rotation=45)
# Adjust the layout automatically so that nothing cuts off
plt.tight_layout()

# Save the chart as an image file in your folder
plt.savefig('expense_chart.png')
print("\n[Success] Chart saved as 'expense_chart.png' inside your folder!")

# Display the chart on your screen
plt.show()
