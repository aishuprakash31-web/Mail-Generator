import streamlit as st
import google.generativeai as genai
import io
from datetime import datetime

# Page config
st.set_page_config(
    page_title="✉️ AI Email Generator Pro",
    page_icon="✉️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS with gradient background
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
.main { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 2rem; }
h1, h2 { color: white !important; font-family: 'Inter', sans-serif; }
.stTextArea, .stTextInput input { 
    background: rgba(255,255,255,0.95) !important; 
    border-radius: 12px !important; 
    border: 2px solid rgba(255,255,255,0.3) !important;
    font-family: 'Inter', sans-serif;
}
.stButton > button {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%) !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    box-shadow: 0 8px 25px rgba(79,172,254,0.4) !important;
    border: none !important;
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 12px 35px rgba(79,172,254,0.6) !important; }
.email-card { 
    background: rgba(255,255,255,0.95) !important; 
    border-radius: 20px !important; 
    padding: 2rem !important; 
    box-shadow: 0 25px 50px rgba(0,0,0,0.15) !important;
    border-left: 6px solid #4facfe !important;
    backdrop-filter: blur(15px) !important;
}
.sidebar .sidebar-content { background: rgba(255,255,255,0.1); backdrop-filter: blur(20px); border-radius: 16px; }
.metric-container { background: rgba(255,255,255,0.95); border-radius: 16px; padding: 1.5rem; }
</style>
""", unsafe_allow_html=True)

st.title("✉️ AI Email Generator Pro")
st.markdown("**Craft professional emails instantly with Google Gemini AI** ✨")

# Secure API Key
api_key = st.sidebar.text_input("🔑 **Gemini API Key**", type="password", 
                               help="Get FREE: https://aistudio.google.com/app/apikey")

if not api_key:
    st.warning("👈 Enter API key to generate emails")
    st.stop()

try:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    st.sidebar.success("✅ Connected!")
except:
    st.error("❌ Invalid key. Get new one from aistudio.google.com")
    st.stop()

# Sidebar - Email Settings
with st.sidebar:
    st.header("👤 **Sender Details**")
    sender_name = st.text_input("Your Name", "Alex Johnson")
    company = st.text_input("Company", "TechCorp")
    sender_email = st.text_input("Your Email", "alex@techcorp.com")
    
    st.header("📧 **Recipient**")
    recipient_name = st.text_input("Recipient Name", "Sarah Wilson")
    recipient_email = st.text_input("Recipient Email", "sarah@company.com")
    
    st.header("🎯 **Email Style**")
    tone = st.selectbox("Tone", ["Professional", "Friendly", "Formal", "Casual", "Persuasive"])
    length = st.selectbox("Length", ["Short (50-100 words)", "Medium (150-250 words)", "Long (300+ words)"])

# Main Content - Tabs
tab1, tab2 = st.tabs(["✨ Generate Email", "📋 Email History"])

with tab1:
    col1, col2 = st.columns([1,1])
    
    with col1:
        st.header("📝 **Email Purpose**")
        purpose = st.text_area("What's the goal of this email?", 
                              height=120, placeholder="Follow up on meeting... Sell product... Thank you note...")
        
        context = st.text_area("Additional context (optional)", 
                              height=100, placeholder="Previous conversations, specific details...")
    
    with col2:
        st.header("📧 **Templates**")
        template = st.selectbox("Quick Start:", [
            "Sales Pitch", "Follow-up", "Thank You", "Introduction", 
            "Job Application", "Meeting Request", "Proposal", "Feedback Request"
        ])
        
        if st.button("🚀 **GENERATE EMAIL**", type="primary", use_container_width=True):
            with st.spinner("Crafting perfect email..."):
                prompt = f"""
                Create a {tone.lower()} {length.lower()} business email:
                
                Sender: {sender_name} ({company})
                Recipient: {recipient_name}
                
                Purpose: {purpose}
                Template: {template}
                Context: {context}
                
                REQUIREMENTS:
                1. Subject line (engaging, 5-8 words)
                2. Greeting (personalized)
                3. Clear purpose in first sentence
                4. Value/benefit focused
                5. Strong CTA (Call to Action)
                6. Professional signature
                
                FORMAT EXACTLY:
                Subject: [Perfect Subject]
                
                Dear [Name],
                
                [Body paragraphs]
                
                Best regards,
                [Sender Name]
                [Company]
                [Email/Phone]
                """
                
                response = model.generate_content(prompt)
                email_content = response.text.strip()
                
                # Parse email
                lines = email_content.split('\n')
                subject_line = next((line for line in lines if line.startswith('Subject:')), 'No subject')
                subject = subject_line.replace('Subject:', '').strip()
                body = '\n'.join(lines[lines.index(subject_line)+1:]).strip()
                
                st.session_state.subject = subject
                st.session_state.body = body
                st.session_state.timestamp = datetime.now().strftime("%H:%M:%S")
    
    # Email Preview
    if 'subject' in st.session_state:
        st.markdown('<div class="email-card">', unsafe_allow_html=True)
        st.markdown(f"### 📧 **{st.session_state.subject}**")
        st.markdown(f"**Dear {recipient_name},**")
        st.markdown(st.session_state.body.replace('\n\n','</br></br>').replace('\n','</br>'), unsafe_allow_html=True)
        st.markdown("---")
        st.markdown(f"**Best regards,**</br>{sender_name}</br>{company}</br>{sender_email}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Action buttons
        col1, col2, col3 = st.columns(3)
        with col1:
            st.download_button("💾 TXT", f"Subject: {st.session_state.subject}\n\n{st.session_state.body}", "email.txt")
        with col2:
            st.download_button("📧 HTML", f"""
            <html><body>
            <h2>{st.session_state.subject}</h2>
            <p>{st.session_state.body.replace('\n','<br>')}</p>
            </body></html>
            """, "email.html")
        with col3:
            st.button("🔄 New Email", on_click=lambda: st.rerun())

with tab2:
    st.header("📋 Recent Emails")
    if "emails" not in st.session_state:
        st.session_state.emails = []
    
    if 'subject' in st.session_state:
        st.session_state.emails.append({
            'subject': st.session_state.subject[:60] + '...',
            'time': st.session_state.get('timestamp', 'Now'),
            'tone': tone
        })
    
    for email in st.session_state.emails[-10:][::-1]:
        with st.expander(f"📧 {email['subject']} ({email['tone']}) - {email['time']}"):
            if 'body' in st.session_state:
                st.write(st.session_state.body[:300] + "...")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align:center; color:rgba(255,255,255,0.8); font-size:14px;'>
    ✨ Built with Streamlit + Google Gemini | Professional Email Generation
</div>
""", unsafe_allow_html=True)
