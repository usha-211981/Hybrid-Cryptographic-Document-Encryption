import streamlit as st
import os
import qrcode
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from PIL import Image
import io
import tempfile
import numpy as np

class FileEncryptionQRSystem:
    def __init__(self):  # Fixed: changed init to __init__
        self.key = None
        
    def generate_key_from_password(self, password, salt=None):
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key, salt
    
    def encrypt_file(self, file_path, password):
        try:
            with open(file_path, 'rb') as file:
                file_data = file.read()
            
            key, salt = self.generate_key_from_password(password)
            cipher = Fernet(key)
            encrypted_data = cipher.encrypt(file_data)
            file_name = os.path.basename(file_path)
            file_size = len(file_data)
            
            return encrypted_data, salt, file_name, file_size
            
        except Exception as e:
            st.error(f"Error encrypting file: {e}")
            return None, None, None, None
    
    def generate_qr_code(self, encrypted_data, salt, file_name):
        try:
            metadata = f"FILE:{file_name}:".encode()
            combined_data = metadata + salt + encrypted_data
            encoded_data = base64.urlsafe_b64encode(combined_data)
            
            qr = qrcode.QRCode(
                version=None,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=4,
                border=2,
            )
            qr.add_data(encoded_data)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            
            img_bytes = io.BytesIO()
            img.save(img_bytes, format='PNG')
            img_bytes.seek(0)
            
            return img_bytes
            
        except Exception as e:
            st.error(f"QR Error: {e}")
            return None
    
    def decrypt_from_qr(self, uploaded_qr, password):
        """Try multiple methods to read QR code"""
        try:
            # Save uploaded QR to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_file:
                tmp_file.write(uploaded_qr.getvalue())
                tmp_path = tmp_file.name
            
            # Method 1: Try OpenCV first
            try:
                import cv2
                
                img = cv2.imread(tmp_path)
                detector = cv2.QRCodeDetector()
                data, vertices_array, binary_qrcode = detector.detectAndDecode(img)
                
                if data:
                    st.success("🔍 QR code read successfully with OpenCV!")
                    encoded_data = data.encode()
                    
                    combined_data = base64.urlsafe_b64decode(encoded_data)
                    
                    # Extract metadata, salt, and encrypted data
                    metadata_end = combined_data.find(b':', 5)
                    file_name = combined_data[5:metadata_end].decode()
                    remaining_data = combined_data[metadata_end+1:]
                    
                    salt = remaining_data[:16]
                    encrypted_data = remaining_data[16:]
                    
                    # Decrypt with the provided password
                    key, _ = self.generate_key_from_password(password, salt)
                    cipher = Fernet(key)
                    decrypted_data = cipher.decrypt(encrypted_data)
                    
                    os.unlink(tmp_path)
                    return decrypted_data, file_name
                else:
                    st.error("❌ OpenCV couldn't read the QR code")
                    
            except ImportError:
                st.error("OpenCV not available")
            
            # Method 2: Try pyzbar as fallback
            try:
                from pyzbar.pyzbar import decode
                img = Image.open(tmp_path)
                decoded_objects = decode(img)
                
                if decoded_objects:
                    st.success("🔍 QR code read successfully with pyzbar!")
                    encoded_data = decoded_objects[0].data
                    
                    combined_data = base64.urlsafe_b64decode(encoded_data)
                    metadata_end = combined_data.find(b':', 5)
                    file_name = combined_data[5:metadata_end].decode()
                    remaining_data = combined_data[metadata_end+1:]
                    
                    salt = remaining_data[:16]
                    encrypted_data = remaining_data[16:]
                    
                    key, _ = self.generate_key_from_password(password, salt)
                    cipher = Fernet(key)
                    decrypted_data = cipher.decrypt(encrypted_data)
                    
                    os.unlink(tmp_path)
                    return decrypted_data, file_name
                    
            except ImportError:
                pass
            
            # Method 3: Manual QR analysis (basic)
            st.error("""
            ❌ **NO QR READER AVAILABLE**
            
            Install one of these:
            ```bash
            # Option 1: OpenCV (recommended)
            pip install opencv-python
            
            # Option 2: pyzbar (if available for your Python version)
            pip install pyzbar
            ```
            
            **Your QR contains the actual encrypted data, but we can't read it without a QR decoder!**
            """)
            
            os.unlink(tmp_path)
            return None, None
                
        except Exception as e:
            st.error(f"Error processing QR: {e}")
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            return None, None

def main():
    st.set_page_config(page_title="Secure File Encryption", page_icon="🔐", layout="wide")
    
    st.title("🔐 Secure File Encryption & Decryption with QR Codes")
    st.markdown("---")
    
    system = FileEncryptionQRSystem()
    
    st.sidebar.title("Navigation")
    option = st.sidebar.radio("Choose Operation:", ["🔒 Encrypt File", "🔓 Decrypt File", "ℹ️ About"])
    
    if option == "🔒 Encrypt File":
        st.header("Encrypt File to QR Code")
        
        uploaded_file = st.file_uploader("Choose a file to encrypt", type=None)
        password = st.text_input("Encryption Password", type="password")
        
        if uploaded_file and password:
            with open(uploaded_file.name, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            if st.button("🚀 Encrypt & Generate QR Code"):
                with st.spinner("Encrypting..."):
                    encrypted_data, salt, file_name, file_size = system.encrypt_file(uploaded_file.name, password)
                    
                    if encrypted_data:
                        st.success("✅ File encrypted successfully!")
                        
                        # Show what was encrypted
                        with open(uploaded_file.name, 'rb') as f:
                            original_content = f.read()
                        
                        try:
                            text_preview = original_content.decode('utf-8')
                            with st.expander("📄 View What You Encrypted"):
                                st.text_area("Original Content", text_preview, height=150, label_visibility="collapsed")
                        except:
                            st.info("📁 Binary file - content preview not available")
                        
                        st.metric("File Name", file_name)
                        st.metric("Original Size", f"{file_size} bytes")
                        
                        qr_image = system.generate_qr_code(encrypted_data, salt, file_name)
                        
                        if qr_image:
                            st.subheader("🎯 Your Encrypted QR Code")
                            st.image(qr_image, use_container_width=True)
                            
                            st.download_button(
                                label="📥 Download QR Code",
                                data=qr_image.getvalue(),
                                file_name=f"encrypted_{file_name}.png",
                                mime="image/png"
                            )
                        
                        st.info("💡 Your actual file is now encrypted in this QR code!")
                
                if os.path.exists(uploaded_file.name):
                    os.remove(uploaded_file.name)
    
    elif option == "🔓 Decrypt File":
        st.header("Decrypt File from QR Code")
        
        uploaded_qr = st.file_uploader("Upload the QR Code you downloaded", type=['png', 'jpg', 'jpeg'])
        decrypt_password = st.text_input("Decryption Password", type="password")
        
        if uploaded_qr:
            st.info(f"📱 QR uploaded: {uploaded_qr.name} ({uploaded_qr.size} bytes)")
            
            if decrypt_password:
                if st.button("🔓 Try to Decrypt from QR"):
                    with st.spinner("Attempting to read QR code..."):
                        decrypted_data, file_name = system.decrypt_from_qr(uploaded_qr, decrypt_password)
                        
                        if decrypted_data:
                            st.success("🎉 SUCCESS! Retrieved actual content from QR!")
                            
                            st.metric("File Recovered", file_name)
                            st.metric("Content Size", f"{len(decrypted_data)} bytes")
                            
                            try:
                                text_content = decrypted_data.decode('utf-8')
                                st.subheader("📝 ACTUAL Content from Your QR:")
                                st.text_area("Real Content", text_content, height=300, label_visibility="collapsed")
                                
                                st.download_button(
                                    label="📥 Download Recovered File",
                                    data=decrypted_data,
                                    file_name=f"recovered_{file_name}",
                                    mime="text/plain"
                                )
                            except:
                                st.warning("📁 Binary file recovered successfully")
                                
                                st.download_button(
                                    label="📥 Download Recovered File",
                                    data=decrypted_data,
                                    file_name=f"recovered_{file_name}",
                                    mime="application/octet-stream"
                                )
    
    else:
        st.header("ℹ️ Setup Instructions")
        st.markdown("""
        ## 🔧 To Enable QR Reading:
        
        **Install OpenCV (works with Python 3.13):**
        ```bash
        pip install opencv-python
        ```
        
        **Then restart the app and try decrypting again.**
        
        ## 📊 Current Status:
        - ✅ **Encryption**: Working perfectly
        - ✅ **QR Generation**: Working perfectly  
        - ❌ **QR Reading**: Needs OpenCV installation
        - ✅ **Your data**: Safe in the QR codes
        
        **Once OpenCV is installed, you'll see your ACTUAL file content when decrypting!**
        """)

if __name__ == "__main__":  # Fixed: changed name to __name__
    main()