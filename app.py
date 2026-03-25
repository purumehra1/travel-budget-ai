import streamlit as st
import os
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="TravelBudget AI", page_icon="🗺️", layout="wide")
st.title("🗺️ TravelBudget AI")
st.caption("Enter your trip details — AI builds a complete itinerary with budget breakdown.")

GEMINI_KEY = os.getenv("GEMINI_API_KEY","")

DEFAULT_PLANS = {
    'Goa': {'days':4,'budget':15000,'breakdown':{'Flights':4500,'Hotel':5000,'Food':2500,'Activities':2000,'Transport':1000},'highlights':['Baga Beach sunrise','Old Goa churches','Night market at Arpora','Dudhsagar Falls day trip']},
    'Manali': {'days':5,'budget':18000,'breakdown':{'Transport':5000,'Hotel':6000,'Food':3000,'Activities':2500,'Misc':1500},'highlights':['Solang Valley snow','Hadimba Temple','Rohtang Pass','Kasol side trip','Old Manali cafes']},
    'Bangkok': {'days':6,'budget':55000,'breakdown':{'Flights':22000,'Hotel':15000,'Food':8000,'Activities':6000,'Transport':4000},'highlights':['Grand Palace','Chatuchak Market','Floating Market','Khaosan Road','Temple hopping']},
    'Dubai': {'days':5,'budget':90000,'breakdown':{'Flights':30000,'Hotel':35000,'Food':12000,'Activities':10000,'Misc':3000},'highlights':['Burj Khalifa','Dubai Mall','Desert Safari','Palm Jumeirah','Gold Souk']},
}

def generate_plan(destination, days, budget, travelers, travel_style, gemini_key):
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel('gemini-2.0-flash')
            prompt = f"""Create a complete travel plan:
- Destination: {destination}
- Duration: {days} days
- Total Budget: ₹{budget:,} (for {travelers} traveler(s))
- Style: {travel_style}

Provide:
1. Day-by-day itinerary (morning/afternoon/evening for each day)
2. Budget breakdown (flights, hotel, food, activities, transport)
3. Top 5 must-do experiences
4. Hidden costs to watch out for
5. Money-saving tips
6. Best time to book
7. Packing list (10 essentials)

Format clearly with headers and bullet points. Budget amounts in INR."""
            resp = model.generate_content(prompt)
            return resp.text, None
        except Exception as e:
            pass

    # Fallback default plan
    dest_key = next((k for k in DEFAULT_PLANS if k.lower() in destination.lower()), None)
    if dest_key:
        plan = DEFAULT_PLANS[dest_key]
        text = f"""## {destination} — {days}-Day Budget Plan (₹{budget:,})

### Day-by-Day Highlights
"""
        for i, highlight in enumerate(plan['highlights'], 1):
            text += f"**Day {i}:** {highlight}\n"
        text += f"""
### Budget Breakdown
Total: ₹{budget:,} for {travelers} traveler(s)

### Tips
- Book flights 6-8 weeks in advance for best prices
- Stay in guesthouses/hostels for budget travel
- Eat at local restaurants — avoid tourist traps
- Pre-book activities online for discounts

*Add Gemini API key for a personalized day-by-day itinerary!*"""
        return text, plan['breakdown']

    return f"""## {destination} — {days}-Day Trip Plan

Your budget of ₹{budget:,} for {travelers} traveler(s) over {days} days = ₹{budget//days:,}/day.

### Suggested Allocation
- Accommodation: ₹{int(budget*0.35):,}
- Food: ₹{int(budget*0.20):,}
- Transport: ₹{int(budget*0.25):,}
- Activities: ₹{int(budget*0.15):,}
- Emergency: ₹{int(budget*0.05):,}

*Add Gemini API key for a full AI-generated itinerary!*""", None

st.divider()
col1, col2, col3 = st.columns(3)
destination = col1.text_input("Destination", placeholder="Goa, Bangkok, Dubai, Manali...")
days        = col2.slider("Trip Duration (days)", 1, 30, 5)
budget      = col3.number_input("Total Budget (₹)", min_value=1000, max_value=1000000, value=20000, step=1000)

col4, col5 = st.columns(2)
travelers    = col4.number_input("Number of Travelers", 1, 20, 1)
travel_style = col5.selectbox("Travel Style", ["Budget Backpacker", "Mid-range Comfort", "Luxury", "Family-Friendly", "Adventure"])

gemini_key = st.text_input("Gemini API Key (for AI itinerary)", type="password", placeholder="AIza...")
if gemini_key: os.environ["GEMINI_API_KEY"] = gemini_key

if st.button("✈️ Generate My Travel Plan", type="primary") and destination:
    with st.spinner(f"Planning your {destination} trip..."):
        plan_text, breakdown = generate_plan(destination, days, budget, travelers, travel_style, os.getenv("GEMINI_API_KEY",""))

    col1, col2, col3 = st.columns(3)
    col1.metric("Destination", destination)
    col2.metric("Daily Budget", f"₹{budget//days//travelers:,}/person")
    col3.metric("Duration", f"{days} days")

    if breakdown:
        fig = px.pie(values=list(breakdown.values()), names=list(breakdown.keys()),
                     title="Budget Breakdown", color_discrete_sequence=px.colors.qualitative.Set3)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("📋 Your Travel Plan")
    st.markdown(plan_text)

st.divider()
st.caption("Built by Puru Mehra | github.com/purumehra1/travel-budget-ai")
