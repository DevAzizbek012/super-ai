import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))

models_list = []
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        models_list.append(m.name)

with open('available_models.txt', 'w') as f:
    f.write('\n'.join(models_list))
print(f"Saved {len(models_list)} models to available_models.txt")
