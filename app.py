import streamlit as st
from google import genai
import PIL.Image
import io
import csv
import time

st.set_page_config(page_title="Stock Metadata AI", layout="wide")

st.title("📸 Adobe & Shutterstock Metadata Generator")
st.write("আপনার ছবি আপলোড করুন এবং এসইও ফ্রেন্ডলি মেটাডাটা তৈরি করুন।")

# সাইডবারে এপিআই কি ইনপুট
api_key = st.sidebar.text_input("Enter Gemini API Key", type="password")

if api_key:
    client = genai.Client(api_key=api_key)
    
    uploaded_files = st.file_uploader("ছবি সিলেক্ট করুন...", type=['eps', 'jpeg', 'png'], accept_multiple_files=True)

    if uploaded_files:
        if st.button("Generate Metadata"):
            results = []
            progress_bar = st.progress(0)
            
            for index, uploaded_file in enumerate(uploaded_files):
                st.write(f"এনালাইসিস হচ্ছে: {uploaded_file.name}")
                img = PIL.Image.open(uploaded_file)
                
                prompt = """Analyze this image for Adobe Stock and Shutterstock. 
                Generate:
                1. Title: SEO title (max 100 chars).
                2. Keywords: 45 keywords (20 of 2-words, 10 of 3-words, 15 of single words).
                Format:
                Title: [Title]
                Keywords: [Keywords separated by commas]"""
                
                try:
                    # ১০ সেকেন্ড বিরতি (লিমিট ঠিক রাখতে)
                    time.sleep(10) 
                    response = client.models.generate_content(model="gemini-2.0-flash", contents=[prompt, img])
                    
                    text = response.text
                    title = text.split('Title:')[1].split('Keywords:')[0].strip()
                    keywords = text.split('Keywords:')[1].strip()
                    
                    results.append([uploaded_file.name, title, keywords])
                    st.success(f"সম্পন্ন: {uploaded_file.name}")
                    
                except Exception as e:
                    st.error(f"এরর ({uploaded_file.name}): {e}")
                
                progress_bar.progress((index + 1) / len(uploaded_files))

            if results:
                # CSV তৈরি
                output = io.StringIO()
                writer = csv.writer(output)
                writer.writerow(['Filename', 'Title', 'Keywords'])
                writer.writerows(results)
                
                st.download_button(
                    label="📥 Download CSV File",
                    data=output.getvalue(),
                    file_name="stock_metadata.csv",
                    mime="text/csv"
                )
else:
    st.warning("দয়া করে সাইডবারে আপনার Gemini API Key প্রদান করুন।")
