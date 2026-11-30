import streamlit as st
import json

# --- 1. APP MEMORY (Using basic Python lists and dictionaries) ---
# This keeps data saved while the app is open
if "users" not in st.session_state:
    st.session_state.users = {
        "admin.bil@astanaboysbil.edu.kz": {"role": "Admin", "banned": False, "friends": []},
        "teacher.test@astanaboysbil.edu.kz": {"role": "Teacher", "banned": False, "friends": []}
    }

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "lost_items" not in st.session_state:
    # Each item is a dictionary with a name, who lost it, and if it is found (True/False)
    st.session_state.lost_items = [
        {"item": "Blue Nike Water Bottle", "owner": "student1@astanaboysbil.edu.kz", "is_found": False}
    ]

if "chats" not in st.session_state:
    st.session_state.chats = {
        "Students, Admin and Teachers": ["Admin: Welcome to BILFoundrop!"],
        "Teachers Only": ["Teacher: Reminder about Friday's assembly."],
        "Friends": []
    }

if "events" not in st.session_state:
    st.session_state.events = ["Lost & Found Box is located near the main entrance."]


# --- 2. REGISTRATION & LOGIN PAGE ---
st.title("🎒 BILFoundrop")

if st.session_state.current_user is None:
    st.subheader("Login or Register")
    role = st.selectbox("Who are you?", ["Student", "Teacher", "Admin"])
    email = st.text_input("School Email (surname.name@astanaboysbil.edu.kz)")
    password = st.text_input("School Email Password", type="password")
    
    # Let new users pick friends who are already registered
    existing_users = list(st.session_state.users.keys())
    selected_friends = st.multiselect("Select your friends already in the app:", existing_users)

    if st.button("Enter App"):
        # Basic IF/ELSE check for official BIL email
        if not email.endswith("@astanaboysbil.edu.kz"):
            st.error("Access Denied! You must use an @astanaboysbil.edu.kz email.")
        elif password == "":
            st.error("Please enter your password.")
        else:
            # Register user if they are new
            if email not in st.session_state.users:
                st.session_state.users[email] = {
                    "role": role, 
                    "banned": False, 
                    "friends": selected_friends
                }
            
            # Check if the user is banned
            if st.session_state.users[email]["banned"] == True:
                st.error("🚫 You have been BANNED from BILFoundrop by a Teacher or Admin.")
            else:
                st.session_state.current_user = email
                st.rerun()

# --- 3. MAIN APP (After logging in) ---
else:
    user_email = st.session_state.current_user
    user_role = st.session_state.users[user_email]["role"]
    
    st.sidebar.write(f"Logged in as: **{user_email}** ({user_role})")
    if st.sidebar.button("Log Out"):
        st.session_state.current_user = None
        st.rerun()

    # Navigation Menu
    page = st.sidebar.radio("Go to:", [
        "🔍 Lost & Found", 
        "💬 Chats", 
        "📢 Reports & Events", 
        "🎨 AI Photo Helper", 
        "🛡️ Safety & Admin Tools"
    ])

    # --- PAGE 1: LOST & FOUND (Your If/Else Logic) ---
    if page == "🔍 Lost & Found":
        st.header("Lost & Found Items")
        
        # Form to report a new lost item
        new_item = st.text_input("What did you lose? (e.g., Black Casio Calculator)")
        if st.button("Post Lost Item"):
            if new_item != "":
                st.session_state.lost_items.append({
                    "item": new_item, 
                    "owner": user_email, 
                    "is_found": False
                })
                st.success("Item posted!")

        st.divider()

        # Display all items using a FOR loop and IF/ELSE statement
        for index, entry in enumerate(st.session_state.lost_items):
            
            # YOUR SPECIFIC IF / ELSE LOGIC:
            if entry["is_found"] == True:
                status_text = "✅ FOUND"
            else:
                status_text = "🔎 FINDING..."

            st.write(f"**{entry['item']}** (Lost by: {entry['owner']}) — Status: **{status_text}**")
            
            # Button to mark as found
            if entry["is_found"] == False:
                if st.button(f"Mark as Found", key=f"btn_{index}"):
                    entry["is_found"] = True
                    st.rerun()

    # --- PAGE 2: CHATS ---
    elif page == "💬 Chats":
        st.header("School Chats")
        
        # Teachers see all 3 chats; Students and Admin see Public and Friends
        if user_role == "Teacher":
            chat_options = ["Students, Admin and Teachers", "Teachers Only", "Friends"]
        else:
            chat_options = ["Students, Admin and Teachers", "Friends"]
            
        chosen_chat = st.selectbox("Choose a chat room:", chat_options)
        
        # Show messages
        for msg in st.session_state.chats[chosen_chat]:
            st.write(msg)
            
        # Send a message
        new_msg = st.text_input("Type a message:")
        if st.button("Send"):
            if new_msg != "":
                st.session_state.chats[chosen_chat].append(f"**{user_email}**: {new_msg}")
                st.rerun()

    # --- PAGE 3: REPORTS & EVENTS (Teachers Only Post) ---
    elif page == "📢 Reports & Events":
        st.header("School Reports & Events")
        
        # Only Teachers can post here
        if user_role == "Teacher":
            new_event = st.text_area("Write a new report or event:")
            if st.button("Post Announcement"):
                st.session_state.events.append(f"Teacher ({user_email}): {new_event}")
                st.success("Posted!")
        else:
            st.info("Only Teachers can post on this page.")

        st.divider()
        for event in st.session_state.events:
            st.write(f"📌 {event}")

    # --- PAGE 4: AI PHOTO GENERATOR (Gemini) ---
    elif page == "🎨 AI Photo Helper":
        st.header("Ask Gemini to Make a Photo")
        st.write("Describe the lost item so AI can generate a picture of what it looks like!")
        
        prompt = st.text_input("Describe the item (e.g., A silver Lenovo laptop with a blue sticker):")
        api_key = st.text_input("Enter your Gemini API Key:", type="password")
        
        if st.button("Generate Photo"):
            if api_key == "" or prompt == "":
                st.warning("Please enter both a description and a Gemini API key.")
            else:
                try:
                    from google import genai
                    from io import BytesIO
                    from PIL import Image
                    
                    client = genai.Client(api_key=api_key)
                    result = client.models.generate_images(
                        model='imagen-3.0-generate-002',
                        prompt=prompt,
                        config=dict(number_of_images=1, output_mime_type="image/jpeg")
                    )
                    for generated_image in result.generated_images:
                        image = Image.open(BytesIO(generated_image.image.image_bytes))
                        st.image(image, caption="AI Generated Image of Lost Item")
                except Exception as e:
                    st.error(f"Error generating image: {e}")

    # --- PAGE 5: SAFETY, DOWNLOADS & QR CODE ---
    elif page == "🛡️ Safety & Admin Tools":
        st.header("Safety, Downloads & Admin Access")

        # 1. BANNING SYSTEM (Only Admin and Teachers can ban Students)
        if user_role in ["Admin", "Teacher"]:
            st.subheader("🚫 Ban a Student")
            student_list = [u for u, info in st.session_state.users.items() if info["role"] == "Student"]
            
            if len(student_list) > 0:
                user_to_ban = st.selectbox("Select student to ban:", student_list)
                if st.button("Ban Student"):
                    st.session_state.users[user_to_ban]["banned"] = True
                    st.error(f"{user_to_ban} has been banned!")
            else:
                st.write("No students registered yet.")
        else:
            st.write("Safety tools are restricted to Teachers and Admins.")

        st.divider()

        # 2. DOWNLOAD DATA BUTTON (Save files to your device anytime)
        st.subheader("📥 Download App Records")
        all_data = json.dumps({
            "lost_items": st.session_state.lost_items,
            "events": st.session_state.events
        }, indent=4)
        
        st.download_button(
            label="Download Lost & Found Report (.json file)",
            data=all_data,
            file_name="BILFoundrop_records.json",
            mime="application/json"
        )

        st.divider()

        # 3. QR CODE FOR ADMIN / PHONE ACCESS
        st.subheader("📱 Scan QR Code to Open on Phone")
        st.write("Scan this QR code with your phone camera to open the app link:")
        # Generates a QR code pointing to your local network URL
        qr_url = "https://qrserver.com"
        st.image(qr_url, caption="Scan to enter BILFoundrop")

