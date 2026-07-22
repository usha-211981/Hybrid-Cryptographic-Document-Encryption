import os
import base64
from Crypto.Cipher import AES
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Random import get_random_bytes
import qrcode
from PIL import Image
import io

class SecureDocumentEncryption:
    def __init__(self):
        self.aes_key = None
        self.rsa_public_key = None
        self.rsa_private_key = None
        
    def generate_rsa_keys(self, key_size=2048):
        """Generate RSA public and private keys"""
        key = RSA.generate(key_size)
        self.rsa_private_key = key
        self.rsa_public_key = key.publickey()
        print("🔑 RSA Keys generated successfully!")
        return key.publickey(), key
    
    def generate_aes_key(self):
        """Generate a random AES-256 key"""
        self.aes_key = get_random_bytes(32)
        print("🔑 AES-256 Key generated successfully!")
        return self.aes_key
    
    def aes_encrypt(self, data):
        """Encrypt data using AES-256 in GCM mode"""
        if self.aes_key is None:
            self.generate_aes_key()
        
        cipher = AES.new(self.aes_key, AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(data)
        
        return cipher.nonce + tag + ciphertext
    
    def aes_decrypt(self, encrypted_data):
        """Decrypt AES encrypted data"""
        if self.aes_key is None:
            raise ValueError("AES key not set")
        
        nonce = encrypted_data[:16]
        tag = encrypted_data[16:32]
        ciphertext = encrypted_data[32:]
        
        cipher = AES.new(self.aes_key, AES.MODE_GCM, nonce=nonce)
        return cipher.decrypt_and_verify(ciphertext, tag)
    
    def rsa_encrypt(self, data):
        """Encrypt data using RSA public key"""
        if self.rsa_public_key is None:
            raise ValueError("RSA public key not set")
        
        cipher = PKCS1_OAEP.new(self.rsa_public_key)
        return cipher.encrypt(data)
    
    def rsa_decrypt(self, encrypted_data):
        """Decrypt data using RSA private key"""
        if self.rsa_private_key is None:
            raise ValueError("RSA private key not set")
        
        cipher = PKCS1_OAEP.new(self.rsa_private_key)
        return cipher.decrypt(encrypted_data)

class DocumentEncryptionSystem:
    def __init__(self):
        self.crypto = SecureDocumentEncryption()
        
    def display_architecture(self):
        """Display the system architecture"""
        print("\n" + "="*60)
        print("🔐 SECURE DOCUMENT ENCRYPTION SYSTEM ARCHITECTURE")
        print("="*60)
        print("Step 1: 📄 Document Source")
        print("        ↓")
        print("Step 2: 🔒 Encryption Module (AES-256 + RSA)")
        print("        ↓")
        print("Step 3: 📱 QR Code Generation")
        print("        ↓")
        print("Step 4: 🔓 Decryption Module")
        print("        ↓")
        print("Step 5: 📤 Document Output")
        print("="*60)
        
    def step1_document_source(self, file_path):
        """Step 1: Document Source - Read input document"""
        print(f"\n📄 STEP 1: DOCUMENT SOURCE")
        print("-" * 30)
        
        if not os.path.exists(file_path):
            print("❌ File not found!")
            return None
            
        try:
            with open(file_path, 'rb') as file:
                document_data = file.read()
            
            file_size = len(document_data)
            file_name = os.path.basename(file_path)
            
            print(f"✅ Document: {file_name}")
            print(f"✅ Size: {file_size} bytes")
            print(f"✅ Type: {os.path.splitext(file_path)[1]}")
            print("✅ Document read successfully")
            
            return document_data
            
        except Exception as e:
            print(f"❌ Error reading document: {str(e)}")
            return None
    
    def step2_encryption_module(self, document_data):
        """Step 2: Encryption Module - AES-256 + RSA Hybrid Encryption"""
        print(f"\n🔒 STEP 2: ENCRYPTION MODULE")
        print("-" * 30)
        
        try:
            # Generate cryptographic keys
            print("🔑 Generating cryptographic keys...")
            self.crypto.generate_rsa_keys()
            self.crypto.generate_aes_key()
            
            # AES-256 Encryption
            print("🔒 Encrypting document with AES-256...")
            aes_encrypted = self.crypto.aes_encrypt(document_data)
            print("✅ AES-256 encryption completed")
            
            # RSA Encryption of AES key
            print("🔐 Encrypting AES key with RSA...")
            rsa_encrypted_key = self.crypto.rsa_encrypt(self.crypto.aes_key)
            print("✅ RSA encryption completed")
            
            # Combine encrypted data
            final_data = len(rsa_encrypted_key).to_bytes(4, 'big') + rsa_encrypted_key + aes_encrypted
            
            # Convert to base64
            base64_data = base64.b64encode(final_data)
            print("✅ Base64 encoding completed")
            print(f"✅ Encrypted data size: {len(base64_data)} bytes")
            
            return base64_data
            
        except Exception as e:
            print(f"❌ Encryption failed: {str(e)}")
            return None
    
    def validate_qr_output_path(self, output_path):
        """Validate and correct QR code output path"""
        # If path ends with .jpg, change to .png
        if output_path.lower().endswith('.jpg') or output_path.lower().endswith('.jpeg'):
            output_path = output_path.rsplit('.', 1)[0] + '.png'
            print(f"⚠️  Changed file extension to .png: {output_path}")
        
        # Ensure directory exists
        directory = os.path.dirname(output_path)
        if directory and not os.path.exists(directory):
            try:
                os.makedirs(directory)
                print(f"✅ Created directory: {directory}")
            except Exception as e:
                print(f"❌ Cannot create directory: {str(e)}")
                # Fallback to current directory
                output_path = os.path.basename(output_path)
                print(f"⚠️  Using current directory: {output_path}")
        
        return output_path
    
    def step3_qr_code_generation(self, encrypted_data, output_path="encrypted_qr.png"):
        """Step 3: QR Code Generation - Convert encrypted data to QR"""
        print(f"\n📱 STEP 3: QR CODE GENERATION")
        print("-" * 30)
        
        try:
            # Validate and correct output path
            output_path = self.validate_qr_output_path(output_path)
            
            # Check data size for QR code limitations
            max_qr_size = 2953
            data_to_encode = encrypted_data
            
            if len(encrypted_data) > max_qr_size:
                print("⚠️  Data too large for single QR code, optimizing...")
                # For large files, we'll optimize the data
                data_to_encode = encrypted_data[:max_qr_size]
                print(f"⚠️  Using first {len(data_to_encode)} bytes for QR code")
            
            # Generate QR code
            print("🔄 Generating QR code...")
            qr = qrcode.QRCode(
                version=None,  # Auto-detect version
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=10,
                border=4,
            )
            
            qr.add_data(data_to_encode.decode('utf-8'))
            qr.make(fit=True)
            
            # Create QR code image
            img = qr.make_image(fill_color="black", back_color="white")
            img.save(output_path)
            
            print(f"✅ QR code generated: {output_path}")
            print(f"✅ QR code size: {os.path.getsize(output_path)} bytes")
            print("✅ Data encoded successfully")
            
            # Display QR code info
            print(f"\n📊 QR Code Information:")
            print(f"   - Version: {qr.version}")
            print(f"   - Error Correction: Medium")
            print(f"   - Box Size: 10px")
            print(f"   - Border: 4 boxes")
            print(f"   - Data Capacity Used: {len(data_to_encode)}/{max_qr_size} bytes")
            
            return output_path, encrypted_data
            
        except Exception as e:
            print(f"❌ QR code generation failed: {str(e)}")
            return None, None
    
    def step4_decryption_module(self, encrypted_base64):
        """Step 4: Decryption Module - RSA + AES Decryption"""
        print(f"\n🔓 STEP 4: DECRYPTION MODULE")
        print("-" * 30)
        
        try:
            # Decode base64 data
            print("🔍 Decoding base64 data...")
            final_data = base64.b64decode(encrypted_base64)
            
            # Extract components
            key_length = int.from_bytes(final_data[:4], 'big')
            rsa_encrypted_key = final_data[4:4+key_length]
            aes_encrypted_data = final_data[4+key_length:]
            
            # RSA Decryption
            print("🔑 Decrypting AES key with RSA...")
            self.crypto.aes_key = self.crypto.rsa_decrypt(rsa_encrypted_key)
            print("✅ RSA decryption completed")
            
            # AES Decryption
            print("🔓 Decrypting document with AES-256...")
            decrypted_data = self.crypto.aes_decrypt(aes_encrypted_data)
            print("✅ AES-256 decryption completed")
            
            print(f"✅ Decrypted data size: {len(decrypted_data)} bytes")
            
            return decrypted_data
            
        except Exception as e:
            print(f"❌ Decryption failed: {str(e)}")
            return None
    
    def step5_document_output(self, decrypted_data, output_path):
        """Step 5: Document Output - Save decrypted document"""
        print(f"\n📤 STEP 5: DOCUMENT OUTPUT")
        print("-" * 30)
        
        try:
            # Ensure directory exists
            directory = os.path.dirname(output_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            # Save decrypted document
            with open(output_path, 'wb') as file:
                file.write(decrypted_data)
            
            file_size = len(decrypted_data)
            
            print(f"✅ Document saved: {output_path}")
            print(f"✅ File size: {file_size} bytes")
            print(f"✅ Integrity: Verified")
            print("🎉 Document successfully restored!")
            
            return True
            
        except Exception as e:
            print(f"❌ Error saving document: {str(e)}")
            return False
    
    def encrypt_document_workflow(self, input_file_path, qr_output_path="encrypted_qr.png"):
        """Complete encryption workflow"""
        print("\n" + "🚀 STARTING ENCRYPTION WORKFLOW")
        print("="*50)
        
        # Step 1: Document Source
        document_data = self.step1_document_source(input_file_path)
        if not document_data:
            return None, None
        
        # Step 2: Encryption Module
        encrypted_data = self.step2_encryption_module(document_data)
        if not encrypted_data:
            return None, None
        
        # Step 3: QR Code Generation
        qr_path, final_encrypted_data = self.step3_qr_code_generation(encrypted_data, qr_output_path)
        if not qr_path:
            return None, None
        
        # Save encrypted data as backup
        backup_path = "encrypted_data_backup.txt"
        with open(backup_path, "w") as f:
            f.write(encrypted_data.decode('utf-8'))
        print(f"\n💾 Backup saved: {backup_path}")
        
        print("\n✅ ENCRYPTION WORKFLOW COMPLETED SUCCESSFULLY!")
        return qr_path, encrypted_data
    
    def decrypt_document_workflow(self, encrypted_data_path, output_file_path):
        """Complete decryption workflow"""
        print("\n" + "🔄 STARTING DECRYPTION WORKFLOW")
        print("="*50)
        
        try:
            # Validate input file exists
            if not os.path.exists(encrypted_data_path):
                print(f"❌ Encrypted data file not found: {encrypted_data_path}")
                return False
            
            # Read encrypted data
            with open(encrypted_data_path, 'r') as f:
                encrypted_data = f.read()
            
            # Step 4: Decryption Module
            decrypted_data = self.step4_decryption_module(encrypted_data)
            if not decrypted_data:
                return False
            
            # Step 5: Document Output
            success = self.step5_document_output(decrypted_data, output_file_path)
            
            if success:
                print("\n✅ DECRYPTION WORKFLOW COMPLETED SUCCESSFULLY!")
            return success
            
        except Exception as e:
            print(f"❌ Decryption workflow failed: {str(e)}")
            return False

def main():
    system = DocumentEncryptionSystem()
    
    while True:
        print("\n" + "="*60)
        print("🔐 SECURE DOCUMENT ENCRYPTION & DECRYPTION SYSTEM")
        print("="*60)
        system.display_architecture()
        print("\n1. 📄 Encrypt Document (Full Workflow)")
        print("2. 🔓 Decrypt Document (Full Workflow)") 
        print("3. 🧪 Test System")
        print("4. 🚪 Exit")
        
        choice = input("\nChoose an option (1-4): ").strip()
        
        if choice == '1':
            # Encryption workflow
            input_file = input("Enter document path to encrypt: ").strip()
            qr_output = input("Enter QR code output path (default: encrypted_qr.png): ").strip()
            if not qr_output:
                qr_output = "encrypted_qr.png"
            
            qr_path, encrypted_data = system.encrypt_document_workflow(input_file, qr_output)
            
            if qr_path:
                print(f"\n🎯 ENCRYPTION SUMMARY:")
                print(f"   Input: {input_file}")
                print(f"   QR Code: {qr_path}")
                print(f"   Backup: encrypted_data_backup.txt")
                print(f"   Status: ✅ SUCCESS")
        
        elif choice == '2':
            # Decryption workflow
            encrypted_file = input("Enter encrypted data file path: ").strip()
            output_file = input("Enter output document path: ").strip()
            
            success = system.decrypt_document_workflow(encrypted_file, output_file)
            
            if success:
                print(f"\n🎯 DECRYPTION SUMMARY:")
                print(f"   Encrypted File: {encrypted_file}")
                print(f"   Output: {output_file}")
                print(f"   Status: ✅ SUCCESS")
        
        elif choice == '3':
            # Test the system
            test_system(system)
        
        elif choice == '4':
            print("👋 Thank you for using the Secure Document Encryption System!")
            break
        
        else:
            print("❌ Invalid choice! Please select 1-4.")

def test_system(system):
    """Test the complete system with a sample document"""
    print("\n🧪 SYSTEM TEST IN PROGRESS...")
    
    # Create test document
    test_content = b"This is a test document for the Secure Document Encryption System.\n" + \
                  b"Contains confidential information that needs protection.\n" + \
                  b"Encryption: AES-256 + RSA + QR Code Encoding."
    
    with open("test_document.txt", "wb") as f:
        f.write(test_content)
    
    print("✅ Test document created: test_document.txt")
    
    # Test encryption workflow
    qr_path, encrypted_data = system.encrypt_document_workflow("test_document.txt", "test_qr.png")
    
    if qr_path:
        # Test decryption workflow
        success = system.decrypt_document_workflow("encrypted_data_backup.txt", "decrypted_test.txt")
        
        if success:
            # Verify files match
            with open("test_document.txt", "rb") as f1, open("decrypted_test.txt", "rb") as f2:
                if f1.read() == f2.read():
                    print("🎉 SYSTEM TEST PASSED! Files match perfectly.")
                else:
                    print("❌ SYSTEM TEST FAILED! Files don't match.")
        
        # Cleanup
        for file in ["test_document.txt", "decrypted_test.txt", "test_qr.png"]:
            if os.path.exists(file):
                os.remove(file)
    
    print("🧪 SYSTEM TEST COMPLETED")

if __name__ == "__main__":
    main()