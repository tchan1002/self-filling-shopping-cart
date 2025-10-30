import streamlit as st
import openai
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

CATALOG = [
    {"name": "Rice noodles", "price": 3.49},
    {"name": "Firm tofu", "price": 2.99},
    {"name": "Bean sprouts", "price": 1.99},
    {"name": "Lime", "price": 0.50},
    {"name": "Fish sauce", "price": 3.79},
    {"name": "Soy sauce", "price": 2.49},
    {"name": "Peanuts", "price": 3.99},
    {"name": "Scallions", "price": 1.29},
    {"name": "Eggs (12ct)", "price": 2.99},
    {"name": "Tamarind paste", "price": 3.29},
    {"name": "Brown rice", "price": 2.69},
    {"name": "Garlic", "price": 0.99},
    {"name": "Onions (2 lb)", "price": 1.79},
    {"name": "Broccoli", "price": 2.29},
    {"name": "Bell pepper", "price": 1.59},
    {"name": "Chicken thighs (1 lb)", "price": 4.99},
    {"name": "Ground beef (1 lb)", "price": 5.49},
    {"name": "Pasta (16 oz)", "price": 1.39},
    {"name": "Tomato sauce (can)", "price": 1.19},
    {"name": "Cheddar cheese (block)", "price": 3.99},
    {"name": "Milk (1 gal)", "price": 3.59},
    {"name": "Yogurt (plain)", "price": 2.49},
    {"name": "Apples (3 lb)", "price": 3.29},
    {"name": "Bananas (bunch)", "price": 1.19},
    {"name": "Carrots (2 lb)", "price": 1.89},
    {"name": "Cucumber", "price": 1.29},
    {"name": "Bread (whole wheat)", "price": 2.79},
    {"name": "Peanut butter (jar)", "price": 2.99},
    {"name": "Canned tuna", "price": 1.39},
    {"name": "Cereal", "price": 3.49},
    {"name": "Olive oil (16 oz)", "price": 4.49},
    {"name": "Salt", "price": 0.79},
    {"name": "Black pepper", "price": 1.09}
]

def ask_gpt_to_filter(request, budget):
    item_list = "\n".join([f"- {item['name']} (${item['price']})" for item in CATALOG])
    prompt = f"""
You are a helpful grocery shopping assistant.

The user wants: "{request}"
Their budget is ${budget}

From this list of available items:
{item_list}

Pick a list of items that best match the request and stay within budget. 

Return only JSON like:
[
  {{ "name": "...", "price": 0.00 }},
  ...
]
Total price must be <= ${budget}.

Do not return any other text or comments. Output only one JSON object.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    try:
        import json
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        st.error(f"GPT output parsing failed: {e}")
        return []

# Streamlit UI
st.title("🛒 Self-Filling Shopping Cart (GPT-Powered)")

user_input = st.text_input("What do you want to buy?")
if user_input:
    import re
    match = re.search(r"\$(\d+)", user_input)
    budget = float(match.group(1)) if match else 20.0

    items = ask_gpt_to_filter(user_input, budget)
    total = sum(item["price"] for item in items)

    st.subheader(f"🧾 Suggested Cart (Total: ${round(total, 2)})")
    for item in items:
        st.write(f"- {item['name']} (${item['price']})")

    if not items:
        st.warning("No items returned. Try a simpler request.")
