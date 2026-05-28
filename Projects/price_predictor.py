import numpy as np
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt

# 1. Create a "Toy Dataset"
# X = square footage(Independent variable)
# y = price in thousands of dollars (Dependent variable)
X = np.array([[1000], [1500], [2000], [2500], [3000], [3500]])
y = np.array([200, 310, 390, 480, 620, 700])

# 2. Initialize and Train the Linear Regression Model
model = LinearRegression()
model.fit(X, y)  # This is where the learning happens

# 3. Make a Prediction
# Let's predict the price of a house with 2800 sq ft
new_house_size = [[2800]]
predicted_price = model.predict(new_house_size)

print(f"Predicted price for a 2800 sq ft house: ${predicted_price[0]:.2f}k")

# 4. Visualize the "Line of Best Fit"
plt.scatter(X, y, color='blue', label='Actual Data')  # The real points
# The line that the model learned
plt.plot(X, model.predict(X), color='red', label='Line of Best Fit')
plt.title('House Price Prediction')
plt.xlabel('Square Feet')
plt.ylabel('Price ($k)')
plt.legend()
plt.show()
