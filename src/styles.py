import streamlit as st

def apply_custom_styles():
    st.markdown("""
    <style>
        /* Modern Minimalist RAG Chatbot Styles */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

        :root {
            --primary-color: #7D8471;
            --bg-main: #FBFBF9;
            --bg-sidebar: #F5F3EF;
            --accent-sage: #7D8471;
            --accent-sand: #C5A07E;
            --text-main: #2D2926;
            --text-muted: #6B665E;
            --user-bubble: #F0F0E8;
            --bot-bubble: #FFFFFF;
            --border-color: #E8E4DE;
            --selection-color: #E6E9E0;
        }

        /* Global Theme Overrides - Kill the RED */
        [data-testid="stAppViewContainer"], [data-testid="stSidebar"], .stApp {
            --primary-color: var(--accent-sage) !important;
        }

        .stApp {
            background-color: var(--bg-main);
            color: var(--text-main);
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        /* Selection & Focus */
        ::selection { background-color: var(--selection-color); }
        
        /* Links */
        a { color: var(--accent-sage) !important; text-decoration: none; border-bottom: 1px solid transparent; }
        a:hover { border-bottom-color: var(--accent-sage); }

        /* Scrollbar */
        * { scrollbar-width: thin; scrollbar-color: var(--border-color) var(--bg-main); }
        ::-webkit-scrollbar { width: 5px; height: 5px; }
        ::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 10px; }
        ::-webkit-scrollbar-thumb:hover { background: var(--accent-sage); }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: var(--bg-sidebar);
            border-right: 1px solid var(--border-color);
        }

        /* Kill all Red focus states */
        *:focus {
            outline: none !important;
            border-color: var(--accent-sage) !important;
            box-shadow: 0 0 0 2px rgba(125, 132, 113, 0.1) !important;
        }

        /* Radio Buttons - Fix selection indicator (No Red) */
        [data-baseweb="radio"] div {
            background-color: transparent !important;
        }
        
        [data-baseweb="radio"] input:checked + div {
            background-color: var(--accent-sage) !important;
            border-color: var(--accent-sage) !important;
        }
        
        /* Horizontal Radio Buttons */
        [data-testid="stHorizontalBlock"] [data-baseweb="radio"] {
            padding: 5px 10px !important;
        }

        /* Chat Input - Heavy Overrides (Kill RED border) */
        [data-testid="stChatInput"] {
            background-color: var(--bg-main) !important;
            border-top: none !important;
        }
        
        [data-testid="stChatInput"] > div {
            border: 1px solid var(--border-color) !important;
            background-color: var(--bot-bubble) !important;
            border-radius: 12px !important;
            transition: border-color 0.2s ease !important;
        }
        
        /* Focus state for chat input (NO RED) */
        [data-testid="stChatInput"] > div:focus-within {
            border-color: var(--accent-sage) !important;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05) !important;
        }
        
        [data-testid="stChatInput"] textarea {
            color: var(--text-main) !important;
            caret-color: var(--accent-sage) !important;
        }

        /* Chat Message Layout */
        [data-testid="stChatMessage"] {
            padding: 1.5rem 0 !important;
            background-color: transparent !important;
        }

        /* Avatars - Monochromatic (No default Red/Blue) */
        [data-testid="stAvatar"] {
            background-color: var(--accent-sage) !important;
            color: white !important;
            border-radius: 8px !important;
        }
        
        [data-testid="stChatMessageUser"] [data-testid="stAvatar"] {
            background-color: var(--accent-sand) !important;
        }
        
        /* Avatar Icon Override */
        [data-testid="stAvatar"] svg, [data-testid="stAvatar"] img {
            filter: brightness(0) invert(1) !important; /* Force icons to be white */
        }

        /* User Bubble */
        [data-testid="stChatMessageUser"] > div:nth-child(2) {
            background-color: var(--user-bubble) !important;
            border-radius: 16px 16px 2px 16px !important;
            color: var(--text-main) !important;
            padding: 1.2rem !important;
        }

        /* Assistant Bubble */
        [data-testid="stChatMessage"]:not([data-testid="stChatMessageUser"]) > div:nth-child(2) {
            background-color: var(--bot-bubble) !important;
            border: 1px solid var(--border-color) !important;
            border-radius: 16px 16px 16px 2px !important;
            color: var(--text-main) !important;
            padding: 1.2rem !important;
            box-shadow: 0 2px 10px rgba(0,0,0,0.02) !important;
        }

        /* Sidebar Heading & Labels */
        [data-testid="stSidebar"] .stMarkdown h1, 
        [data-testid="stSidebar"] .stMarkdown h2,
        [data-testid="stSidebar"] .stMarkdown h3 {
            color: #2D2926 !important;
            font-size: 1.1rem !important;
            font-weight: 600 !important;
            margin-top: 1rem !important;
        }
        
        [data-testid="stSidebar"] p {
            color: #6B665E !important;
            font-weight: 500 !important;
        }

        /* Fix Radio Button Selection */
        [data-baseweb="radio"] div {
            color: #2D2926 !important;
        }
        
        [data-baseweb="radio"] input:checked + div {
            background-color: #7D8471 !important;
        }

        /* Header - KILL THE TOP BLACK BOX */
        header[data-testid="stHeader"] {
            background-color: transparent !important;
        }

        /* Selectbox / Dropdowns (Kill Dark Background) */
        div[data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            border-color: #E8E4DE !important;
            color: #2D2926 !important;
        }
        
        div[data-baseweb="popover"] {
            background-color: #FFFFFF !important;
        }

        /* Radio Buttons Selection Fix */
        [data-baseweb="radio"] div, 
        [data-baseweb="radio"] label,
        [data-baseweb="radio"] p {
            background-color: transparent !important;
            color: #2D2926 !important;
        }
        
        [data-baseweb="radio"] input:checked + div {
            background-color: #7D8471 !important;
        }

        /* File Uploader - KILL THE BLACK BOX */
        [data-testid="stFileUploaderDropzone"],
        [data-testid="stFileUploaderDropzone"] > div {
            background-color: #FFFFFF !important;
            border: 2px dashed #E8E4DE !important;
            color: #2D2926 !important;
        }
        
        [data-testid="stFileUploaderDropzone"] section {
            background-color: #FFFFFF !important;
        }

        /* Chat Input - Force White Textarea */
        [data-testid="stChatInput"] textarea {
            background-color: #FFFFFF !important;
            color: #2D2926 !important;
            border: none !important;
        }

        /* Chat Input Area Refinement */
        .stChatInputContainer {
            background-color: #FFFFFF !important;
            border: 1px solid #E8E4DE !important;
            border-radius: 12px !important;
            padding: 2px !important;
        }

        /* Chat Input Bottom Area */
        div[data-testid="stBottom"], 
        div[data-testid="stBottomBlockContainer"] {
            background-color: #FBFBF9 !important;
        }

        /* Buttons Styling */
        div.stButton > button {
            background-color: #FFFFFF !important;
            color: #2D2926 !important;
            border: 1px solid #E8E4DE !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            height: 2.8rem !important;
            transition: all 0.2s ease !important;
        }

        div.stButton > button:hover {
            border-color: #7D8471 !important;
            color: #7D8471 !important;
            background-color: #FBFBF9 !important;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05) !important;
        }

        /* Message Bubbles */
        [data-testid="stChatMessage"] {
            padding: 1rem 0 !important;
        }

        /* Avatars */
        [data-testid="stAvatar"] {
            background-color: #7D8471 !important;
        }

        /* Sources Expander */
        .streamlit-expanderHeader {
            background-color: transparent !important;
            border: none !important;
            color: #7D8471 !important;
            font-weight: 600 !important;
        }
        
        .streamlit-expanderContent {
            border-left: 2px solid #7D8471 !important;
            background-color: #FBFBF9 !important;
            margin-top: 5px !important;
        }
        
        p, li {
            line-height: 1.6;
        }
        /* Scrollbar Styling */
        ::-webkit-scrollbar {
            width: 8px;
        }
        ::-webkit-scrollbar-track {
            background: var(--bg-main);
        }
        ::-webkit-scrollbar-thumb {
            background: var(--border-color);
            border-radius: 10px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: var(--accent-sand);
        }
    </style>
    """, unsafe_allow_html=True)
