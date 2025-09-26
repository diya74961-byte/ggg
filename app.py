
import streamlit as st
import hashlib
import datetime
import json
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib import colors
import os

# ---------------------- Blockchain Logic ---------------------- #
class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = str(self.index) + str(self.timestamp) + json.dumps(self.data, sort_keys=True) + self.previous_hash
        return hashlib.sha256(block_string.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.datetime.now()), {"message": "Genesis Block"}, "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, new_data):
        prev_block = self.get_latest_block()
        new_block = Block(len(self.chain), str(datetime.datetime.now()), new_data, prev_block.hash)
        self.chain.append(new_block)


# ---------------------- Certificate Generator ---------------------- #
def generate_certificate(name, uid, course, filename, logo_path="Screenshot 2025-09-26 221419.png"):
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    # Border rectangle
    c.setStrokeColor(colors.black)
    c.setLineWidth(4)
    c.rect(40, 40, width - 80, height - 80)

    # Logo at top center
    if os.path.exists(logo_path):
        c.drawImage(logo_path, width/2 - 50, height - 150, width=100, height=100, preserveAspectRatio=True)

    # Title
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(width/2, height - 180, "Certificate of Achievement")

    # Body text
    c.setFont("Helvetica", 12)
    text = c.beginText(70, height - 220)
    text.setLeading(18)
    body = f"""This is to proudly certify that
{name}

has been awarded this certificate in recognition of his/her valuable presence and wholehearted participation in
{course}, organized by Chandigarh University.

During the course of this program, he/she has exhibited remarkable enthusiasm, sincerity, and dedication. His/Her willingness to learn, active involvement, and positive attitude have contributed significantly to the success of the event.

This certificate is a testimony of his/her genuine efforts and constructive engagement, which have left a lasting impression. We truly appreciate the commitment, discipline, and energy demonstrated throughout the activity.

We extend our warmest congratulations and best wishes for his/her continued personal, academic, and professional growth, and hope that this achievement will inspire further accomplishments in the future."""
    for line in body.split("\n"):
        text.textLine(line)
    c.drawText(text)

    # Footer with HOD & Deputy HOD
    c.setFont("Helvetica-Bold", 12)
    c.drawString(70, 100, "HOD: Dr. Vipin Sharma")
    c.drawString(width - 250, 100, "Deputy HOD: Dr. Divya Dang")

    c.setFont("Helvetica", 10)
    c.drawCentredString(width/2, 70, f"Issued on: {datetime.date.today()} | Issued by Chandigarh University")

    c.save()


# ---------------------- Streamlit UI ---------------------- #
st.title("🎓 Blockchain-based Student Certificate Verification")

# Initialize blockchain in session state
if "blockchain" not in st.session_state:
    st.session_state.blockchain = Blockchain()

menu = ["Add Certificate", "View Blockchain", "Verify Certificate"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Add Certificate":
    st.subheader("➕ Add a new Certificate")

    name = st.text_input("Student Full Name")
    uid = st.text_input("Student UID")
    course = st.text_input("Course/Event")

    if st.button("Issue Certificate"):
        if name.strip() == "" or uid.strip() == "":
            st.error("❌ Name and UID are mandatory!")
        else:
            data = {"name": name.strip(), "uid": uid.strip(), "course": course.strip()}
            st.session_state.blockchain.add_block(data)

            # Generate PDF
            pdf_filename = f"certificate_{uid}.pdf"
            generate_certificate(name, uid, course, pdf_filename)

            with open(pdf_filename, "rb") as f:
                st.download_button("📥 Download Certificate (PDF)", f, file_name=pdf_filename)

            st.success("✅ Certificate issued and added to blockchain!")

elif choice == "View Blockchain":
    st.subheader("📜 Blockchain Ledger")
    for block in st.session_state.blockchain.chain:
        st.json({
            "Index": block.index,
            "Timestamp": block.timestamp,
            "Data": block.data,
            "Hash": block.hash,
            "Prev_Hash": block.previous_hash
        })

elif choice == "Verify Certificate":
    st.subheader("🔍 Verify Certificate")

    search_name = st.text_input("Enter Student Full Name for verification")
    search_uid = st.text_input("Enter Student UID for verification")

    if st.button("Verify"):
        found = False
        for block in st.session_state.blockchain.chain:
            data = block.data
            if isinstance(data, dict):
                if data.get("name", "").lower().strip() == search_name.lower().strip() and data.get("uid", "").lower().strip() == search_uid.lower().strip():
                    st.success(f"✅ Certificate Verified for {search_name} (UID: {search_uid})")
                    found = True
                    break
        if not found:
            st.error("❌ Certificate Not Found!")
