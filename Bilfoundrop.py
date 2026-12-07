import streamlit as st
import json

# --- PAGE CONFIG & BRIGHT VISUAL THEME ---
st.set_page_config(page_title="BILFoundrop", page_icon="🎒", layout="centered")

st.markdown("""
<style>
    /* Bright gradient header banner */
    .main-banner {
        background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 50%, #FFD166 100%);
        padding: 22px;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    .main-banner h1 {
        color: white;
        margin: 0;
        font-size: 2.2rem;
    }
    .main-banner p {
        color: #FFFDF7;
        margin: 5px 0 0 0;
        font-size: 1.05rem;
    }
    /* Bright cards for Lost & Found items */
    .item-card {
        background-color: #FFF9EC;
        border-left: 6px solid #FF9F1C;
        padding: 15px;
        border-radius: 12px;
        margin-bottom: 12px;
        color: #1D3557;
    }
    .found-card {
        background-color: #E8F8F5;
        border-left: 6px solid #2EC4B6;
        padding: 15px;
        border-radius: 12px;
        margin-bottom: 12px;
        color: #1D3557;
    }
</style>
""", unsafe_allow_html=True)

# --- 1. SHARED ONLINE SERVER MEMORY (@st.cache_resource) ---
# Everyone visiting your Streamlit link shares this exact data live!
@st.cache_resource
def get_shared_database():
    return {
        "users": {
            "admin.bil@astanaboysbil.edu.kz": {"role": "Admin", "banned": False, "friends": []},
            "teacher.test@astanaboysbil.edu.kz": {"role": "Teacher", "banned": False, "friends": []}
        },
        "lost_items": [
            {
                "item": "Blue Nike Water Bottle",
                "owner": "student1@astanaboysbil.edu.kz",
                "is_found": False,
                "found_by": None
            }
        ],
        "chats": {
            "Students, Admin and Teachers": ["🛡️ Admin: Welcome to BILFoundrop!"],
            "Teachers Only": ["🍎 Teacher: Reminder about Friday's assembly."],
            "Friends": []
        },
        "events": ["📍 Lost & Found Box is located near the main entrance."]
    }

db = get_shared_database()

# Track which individual user is logged in on their own phone
if "current_user" not in st.session_state:
    st.session_state.current_user = None

# --- BRIGHT HEADER ---
st.markdown("""
<div class="main-banner">
    <h1>🎒 BILFoundrop</h1>
    <p>Astana Bilim-Innovation Lyceum • Live Lost & Found Hub</p>
</div>
""", unsafe_allow_html=True)

# --- 2. REGISTRATION & LOGIN PAGE ---
if st.session_state.current_user is None:
    st.subheader("🔑 Login or Register")
    role = st.selectbox("Who are you?", ["Student", "Teacher", "Admin"])
    email = st.text_input("School Email (surname.name@astanaboysbil.edu.kz)")
    
    if role == "Teacher":
        password = st.text_input("Enter Teacher Role Password:", type="password")
    elif role == "Admin":
        password = st.text_input("Enter Admin Role Password:", type="password")
    else:
        password = st.text_input("School Email Password:", type="password")

    existing_users = list(db["users"].keys())
    selected_friends = st.multiselect("Select your friends already in the app:", existing_users)

    if st.button("🚀 Enter App", type="primary"):
        if not email.endswith("@astanaboysbil.edu.kz"):
            st.error("❌ Access Denied! You must use an @astanaboysbil.edu.kz email.")
        elif role == "Teacher" and password != "teachersonly123$":
            st.error("❌ Wrong Teacher password! Access denied.")
        elif role == "Admin" and password != "adminonly123$":
            st.error("❌ Wrong Admin password! Access denied.")
        elif role == "Student" and password == "":
            st.error("❌ Please enter your password.")
        else:
            # Register user if new, or update role if logging in with valid role password
            if email not in db["users"]:
                db["users"][email] = {
                    "role": role,
                    "banned": False,
                    "friends": selected_friends
                }
            else:
                db["users"][email]["role"] = role

            # Check if banned
            if db["users"][email]["banned"]:
                st.error("🚫 You have been BANNED from BILFoundrop by a Teacher or Admin.")
            else:
                st.session_state.current_user = email
                st.rerun()

# --- 3. MAIN APP (After logging in) ---
else:
    user_email = st.session_state.current_user
    
    # Kick user out immediately if an Admin banned them while they were online
    if db["users"].get(user_email, {}).get("banned", False):
        st.session_state.current_user = None
        st.rerun()

    user_role = db["users"][user_email]["role"]

    col1, col2 = st.columns([3, 1])
    with col1:
        st.success(f"👤 Logged in as: **{user_email}** (`{user_role}`)")
    with col2:
        if st.button("🚪 Log Out"):
            st.session_state.current_user = None
            st.rerun()

    # Navigation Menu
    page = st.radio("Go to:", [
        "🔍 Lost & Found",
        "💬 Chats",
        "📢 Reports & Events",
        "🎨 AI Photo Helper",
        "🛡️ Safety & Admin Tools"
    ], horizontal=True)

    # --- PAGE 1: LOST & FOUND ---
    if page == "🔍 Lost & Found":
        st.header("🔍 Lost & Found Items")

        new_item = st.text_input("What did you lose? (e.g., Black Casio Calculator)")
        if st.button("➕ Post Lost Item", type="primary"):
            if new_item.strip() != "":
                db["lost_items"].append({
                    "item": new_item.strip(),
                    "owner": f"{user_email} ({user_role})",
                    "is_found": False,
                    "found_by": None
                })
                st.balloons()
                st.success("✅ Item posted live for everyone!")
                st.rerun()

        st.divider()

        for index, entry in enumerate(db["lost_items"]):
            if entry["is_found"]:
                finder_info = entry.get("found_by", "Unknown user")
                st.markdown(f"""
                <div class="found-card">
                    <strong>✅ FOUND: {entry['item']}</strong><br>
                    Lost by: {entry['owner']}<br>
                    🎉 <b>Marked as found by:</b> {finder_info}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="item-card">
                    <strong>🔎 FINDING: {entry['item']}</strong><br>
                    Lost by: {entry['owner']}
                </div>
                """, unsafe_allow_html=True)

                if st.button(f"✅ Mark '{entry['item']}' as Found", key=f"btn_{index}"):
                    entry["is_found"] = True
                    # Records the exact email and role of the person who pressed the button!
                    entry["found_by"] = f"{user_email} ({user_role})"
                    st.rerun()

    # --- PAGE 2: CHATS (With Admin Delete Button) ---
    elif page == "💬 Chats":
        st.header("💬 Live School Chats")

        if user_role in ["Teacher", "Admin"]:
            chat_options = ["Students, Admin and Teachers", "Teachers Only", "Friends"]
        else:
            chat_options = ["Students, Admin and Teachers", "Friends"]

        chosen_chat = st.selectbox("Choose a chat room:", chat_options)

        # Show messages with a Delete button if logged in as Admin
        for i, msg in enumerate(db["chats"][chosen_chat]):
            c1, c2 = st.columns([5, 1])
            with c1:
                st.info(msg)
            with c2:
                if user_role == "Admin":
                    if st.button("🗑️", key=f"del_{chosen_chat}_{i}", help="Delete message"):
                        db["chats"][chosen_chat].pop(i)
                        st.rerun()

        new_msg = st.text_input("Type a message:")
        if st.button("📨 Send", type="primary"):
            if new_msg.strip() != "":
                db["chats"][chosen_chat].append(f"**{user_email} ({user_role})**: {new_msg.strip()}")
                st.rerun()

    # --- PAGE 3: REPORTS & EVENTS (Teachers & Admins Can Post) ---
    elif page == "📢 Reports & Events":
        st.header("📢 School Reports & Events")

        if user_role in ["Teacher", "Admin"]:
            new_event = st.text_area("Write a new announcement or event:")
            if st.button("📣 Post Announcement", type="primary"):
                if new_event.strip() != "":
                    db["events"].append(f"**{user_role} ({user_email})**: {new_event.strip()}")
                    st.success("✅ Announcement published!")
                    st.rerun()
        else:
            st.warning("ℹ️ Only Teachers and Admins can post announcements here.")

        st.divider()
        for event in db["events"]:
            st.success(f"📌 {event}")

    # --- PAGE 4: AI PHOTO HELPER (Direct Working Websites) ---
    elif page == "🎨 AI Photo Helper":
        st.header("🎨 AI Lost-Item Photo Generator")
        st.write("Generate a clear picture of your lost item using free AI image sites—no API keys needed:")

        st.link_button("✨ Open Google Gemini (Create Item Photo)", "https://google.com", type="primary")
        st.link_button("🖼️ Open Google ImageFX (Free AI Image Tool)", "https://withgoogle.com")

        st.info("💡 **Tip:** Type a description like *'A black Casio scientific calculator on a wooden school desk'* on the site, save the photo to your phone, and share it!")

    # --- PAGE 5: SAFETY, DOWNLOADS & QR CODE ---
    elif page == "🛡️ Safety & Admin Tools":
        st.header("🛡️ Safety, Downloads & Admin Access")

        # BANNING SYSTEM: Only Students appear in this list (Teachers cannot be banned)
        if user_role in ["Admin", "Teacher"]:


