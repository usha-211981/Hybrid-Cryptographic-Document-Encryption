import os
import base64
import hashlib
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import qrcode
import getpass

class SimpleSecureQRSystem:
    def __init__(self):
        self.password_hash = None
    
    def derive_key_from_password(self, password, salt=None):
        if salt is None:
            salt = get_random_bytes(16)
        key = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000, 32)
        return key, salt
    
    def encrypt_text(self, text_data, password):
        key, salt = self.derive_key_from_password(password)
        cipher = AES.new(key, AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(text_data.encode('utf-8'))
        encrypted_data = salt + cipher.nonce + tag + ciphertext
        return base64.b64encode(encrypted_data).decode('utf-8')
    
    def decrypt_text(self, encrypted_base64, password):
        encrypted_data = base64.b64decode(encrypted_base64)
        salt = encrypted_data[:16]
        nonce = encrypted_data[16:32]
        tag = encrypted_data[32:48]
        ciphertext = encrypted_data[48:]
        key, _ = self.derive_key_from_password(password, salt)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        decrypted_data = cipher.decrypt_and_verify(ciphertext, tag)
        return decrypted_data.decode('utf-8')
    
    def generate_qr_code(self, data, output_path="secure_qr.png"):
        qr = qrcode.QRCode(version=8, box_size=10, border=4)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(output_path)
        return output_path
    
    def read_file_data(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except:
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except Exception as e:
                return None

def main():
    system = SimpleSecureQRSystem()
    
    while True:
        print("\n" + "="*50)
        print(" SECURE QR ENCRYPTION SYSTEM")
        print("="*50)
        print("1. Encrypt File → Generate QR")
        print("2. Decrypt QR Data → Show Original Text")
        print("3. Exit")
        choice = input("\nChoose option: ").strip()
        
        if choice == '1':
            file_path = input("\n📁 Enter your text file path: ").strip()
            if not os.path.exists(file_path):
                print(" File not found!")
                continue
            
            text_data = system.read_file_data(file_path)
            if text_data is None:
                print(" Cannot read file! Try .txt file.")
                continue
            
            print(f"✅ File loaded: {len(text_data)} characters")
            print(f"📄 Preview: {text_data[:50]}...")
            
            password = getpass.getpass(" Enter encryption password: ")
            confirm = getpass.getpass(" Confirm password: ")
            if password != confirm:
                print(" Passwords don't match!")
                continue
            
            print("\n🔄 Encrypting your file data...")
            encrypted_data = system.encrypt_text(text_data, password)
            print("✅ Your file data encrypted successfully!")
            
            print("\n📱 Generating QR code...")
            qr_path = system.generate_qr_code(encrypted_data)
            print(f"✅ QR code generated: {qr_path}")
            
            with open("encrypted_data.txt", "w") as f:
                f.write(encrypted_data)
            print(" Encrypted data saved: encrypted_data.txt")
            
            print(" Your file data encrypted and stored in QR code!")
        
        elif choice == '2':
            encrypted_file = input("\n📁 Enter encrypted data file: ").strip()
            if not os.path.exists(encrypted_file):
                print(" File not found!")
                continue
            
            with open(encrypted_file, "r") as f:
                encrypted_data = f.read().strip()
            
            password = getpass.getpass("🔐 Enter decryption password: ")
            
            print("\n Decrypting QR data...")
            try:
                decrypted_text = system.decrypt_text(encrypted_data, password)
                print("✅ Data decrypted successfully!")
                
                print("\n" + "="*50)
                print(" YOUR ORIGINAL DATA RETRIEVED:")
                print("="*50)
                print(decrypted_text)
                print("="*50)
                print(" This is your exact original data!")
                
            except Exception:
                print(" Decryption failed! Wrong password.")
        
        elif choice == '3':
            print("\n👋 Goodbye!")
            break
        
        else:
            print(" Invalid option!")

if __name__ == "__main__":
    main()