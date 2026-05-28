import google.generativeai as genai

# Use the same API key you used in career_pilot.py
genai.configure(api_key="AIzaSyBETTWnBbLJhBufmaAxmGIMUbMyQ1XwTfs")

for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)


# AIzaSyDN-eUD1dD3DnyM3sU54bqi2QlPSb0JvmE
