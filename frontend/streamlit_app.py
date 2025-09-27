# streamlit_app.py
import streamlit as st
import requests
import tempfile
import os

# Backend URL (set via Docker Compose service name or localhost)
BACKEND_URL = os.environ.get("BACKEND_URL", "http://backend:8000")
API_ENDPOINT = f"{BACKEND_URL}/screen"

st.set_page_config(page_title="AI Resume Screener", page_icon="📄", layout="centered")
st.title("📄 AI Resume Screener")
st.write("Upload a CV (PDF/DOCX) and paste a job description below.")

# Upload CV
uploaded_file = st.file_uploader("Upload your CV (PDF/DOCX)", type=["pdf", "docx"])

# Job description textarea
job_description = st.text_area("Job description (paste or type here)", height=200)

# Button to check
if st.button("Check Match"):
    if not job_description.strip():
        st.warning("Please provide a job description.")
    else:
        try:
            # Prepare file to send
            if uploaded_file:
                suffix = os.path.splitext(uploaded_file.name)[1]
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(uploaded_file.getbuffer())
                    tmp_path = tmp.name
                files = {"file": open(tmp_path, "rb")}
            else:
                # create empty txt if no file uploaded
                with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
                    tmp.write(b"")
                    tmp_path = tmp.name
                files = {"file": open(tmp_path, "rb")}

            # Prepare form data
            data = {"job_description": job_description}

            # Send request
            with st.spinner("Computing similarity..."):
                response = requests.post(API_ENDPOINT, files=files, data=data, timeout=60)

            # Close and remove temp file
            files["file"].close()
            try:
                os.remove(tmp_path)
            except Exception:
                pass

            # Display result
            if response.status_code == 200:
                result = response.json()
                score = result.get("similarity_score")
                if score is not None:
                    st.subheader("Result")
                    if score > 0.5:
                        st.success(f"Match Score: {score} — Strong match ✅")
                    else:
                        st.warning(f"Match Score: {score} — Weak match ⚠️")
                else:
                    st.info("No score returned from backend.")
            else:
                st.error(f"Backend error: {response.status_code} — {response.text}")

        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")
