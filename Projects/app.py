from sklearn.linear_model import LinearRegression
import streamlit as st
import pandas as pd
import numpy as np


# 1. THE BRAINS (ML Logic)
# We use the same data and model as before
X = np.array([[1000], [1500], [2000], [2500], [3000], [3500]])
y = np.array([200, 310, 390, 480, 620, 700])

model = LinearRegression()
model.fit(X, y)

# 2. THE BEAUTY (Streamlit UI)
st.set_page_config(page_title="House Price Predictor", page_icon="🏠")

st.title("House Price Predictor")
st.write("Enter the square footage of the house to predict its price.")

# Craete an input slider for the user to enter the square footage
sq_ft = st.slider("Square Footage", min_value=500,
                  max_value=5000, value=2000, step=100)

# Create a "Predict" button
if st.button("Predict Price"):
    # Reshape the input for the model and make a prediction
    input_data = np.array([[sq_ft]])
    prediction = model.predict(input_data)

    # Display the predicted price to the user
    st.success(f"Estimated Price: ${prediction[0]:.2f}k")

    # Add some fun context
    st.info(
        f"At {sq_ft} sq ft, your estimated cost per sq ft is approximately ${(prediction[0]*1000)/sq_ft :.2f} 🏡💰")

# Optional: Show the training data to the user
if st.checkbox("Show Training Data"):
    chart_data = pd.DataFrame({'SqFt': X.flatten(), 'Price ($k)': y})
    st.write(chart_data)
