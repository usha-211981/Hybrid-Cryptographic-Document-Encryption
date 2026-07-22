import os
import base64
import qrcode
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes


# =============================
# RSA KEY GENERATION
# =============================
def generate_rsa_keys():
    key = RSA.generate(2048)
    private_key = key.export_key()
    public_key = key.publickey().export_key()

    with open("private_key.pem", "wb") as f:
        f.write(private_key)

    with open("public_key.pem", "wb") as f:
        f.write(public_key)

    print("🔑 RSA Keys Generated!")
    print("➡ private_key.pem")
    print("➡ public_key.pem")


# =============================
# AES + RSA HYBRID ENCRYPTION
# =============================
def encrypt_data_with_rsa(data, rsa_public_key_path):
    # AES encryption
    aes_key = get_random_bytes(32)
    cipher_aes = AES.new(aes_key, AES.MODE_GCM)
    ciphertext, tag = cipher_aes.encrypt_and_digest(data)

    # RSA encryption of AES key
    public_key = RSA.import_key(open(rsa_public_key_path).read())
    cipher_rsa = PKCS1_OAEP.new(public_key)
    encrypted_aes_key = cipher_rsa.encrypt(aes_key)

    # Final package
    final_data = encrypted_aes_key + cipher_aes.nonce + tag + ciphertext
    return base64.b64encode(final_data).decode()


# =============================
# HYBRID DECRYPTION
# =============================
def decrypt_data_with_rsa(encoded_data, rsa_private_key_path):
    raw = base64.b64decode(encoded_data)

    # Extract sections
    encrypted_aes_key = raw[:256]         # RSA 2048 = 256 bytes
    nonce = raw[256:272]                  # AES nonce 16 bytes
    tag = raw[272:288]                    # AES tag 16 bytes
    ciphertext = raw[288:]                # Remaining is ciphertext

    # Decrypt AES key using private RSA key
    private_key = RSA.import_key(open(rsa_private_key_path).read())
    cipher_rsa = PKCS1_OAEP.new(private_key)
    aes_key = cipher_rsa.decrypt(encrypted_aes_key)

    # AES decrypt full data
    cipher_aes = AES.new(aes_key, AES.MODE_GCM, nonce=nonce)
    decrypted_data = cipher_aes.decrypt_and_verify(ciphertext, tag)

    return decrypted_data


# =============================
# QR CODE FUNCTION
# =============================
def generate_qr(data, filename="secure_qr.png"):
    qr = qrcode.QRCode(version=10, box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image()
    img.save(filename)
    print(f"📱 QR Code saved as: {filename}")


# =============================
# FILE HANDLING FUNCTIONS
# =============================
def encrypt_file(file_path, rsa_public_key_path):
    """Encrypt any file without previewing content"""
    try:
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        # Get file name and extension for reconstruction
        file_name = os.path.basename(file_path)
        
        # Encrypt file data
        encrypted_data = encrypt_data_with_rsa(file_data, rsa_public_key_path)
        
        # Save encrypted data with original filename info
        output_filename = f"encrypted_{file_name}.secure"
        with open(output_filename, 'w') as f:
            f.write(encrypted_data)
        
        # Also generate QR code with encrypted data
        qr_filename = f"qr_{file_name}.png"
        generate_qr(encrypted_data, qr_filename)
        
        print(f"✅ File encrypted successfully!")
        print(f"📁 Encrypted file: {output_filename}")
        print(f"📱 QR Code: {qr_filename}")
        
        return encrypted_data
        
    except FileNotFoundError:
        print("❌ File not found!")
        return None
    except Exception as e:
        print(f"❌ Error encrypting file: {e}")
        return None


def decrypt_file(encrypted_file_path, rsa_private_key_path, output_filename=None):
    """Decrypt file and save to original format"""
    try:
        with open(encrypted_file_path, 'r') as f:
            encrypted_data = f.read()
        
        # Decrypt the data
        decrypted_data = decrypt_data_with_rsa(encrypted_data, rsa_private_key_path)
        
        # Determine output filename
        if not output_filename:
            # Remove 'encrypted_' and '.secure' from filename
            original_name = encrypted_file_path.replace('encrypted_', '').replace('.secure', '')
            output_filename = f"decrypted_{original_name}"
        
        # Save decrypted file
        with open(output_filename, 'wb') as f:
            f.write(decrypted_data)
        
        print(f"✅ File decrypted successfully!")
        print(f"📁 Decrypted file: {output_filename}")
        
        return decrypted_data
        
    except FileNotFoundError:
        print("❌ Encrypted file not found!")
        return None
    except Exception as e:
        print(f"❌ Error decrypting file: {e}")
        return None


# =============================
# MAIN MENU
# =============================
def main():
    while True:
        print("\n" + "="*30)
        print("🔐 HYBRID SECURE QR SYSTEM")
        print("="*30)
        print("1. Generate RSA Keys")
        print("2. Encrypt Text → QR")
        print("3. Encrypt File → QR")
        print("4. Decrypt QR Data (Text)")
        print("5. Decrypt File")
        print("6. Exit")

        choice = input("Choose: ")

        if choice == "1":
            generate_rsa_keys()

        elif choice == "2":
            text = input("Enter text to encrypt: ")
            data = encrypt_data_with_rsa(text.encode(), "public_key.pem")
            generate_qr(data)
            with open("encrypted_data.txt", "w") as f:
                f.write(data)
            print("💾 Saved to encrypted_data.txt")

        elif choice == "3":
            file_path = input("Enter file path to encrypt: ")
            if os.path.exists(file_path):
                print("🔄 Encrypting file...")
                encrypt_file(file_path, "public_key.pem")
            else:
                print("❌ File not found!")

        elif choice == "4":
            if os.path.exists("encrypted_data.txt"):
                with open("encrypted_data.txt", "r") as f:
                    encoded = f.read()
                decrypted = decrypt_data_with_rsa(encoded, "private_key.pem")
                print("\n🎉 ORIGINAL DATA:")
                print(decrypted.decode())
            else:
                print("❌ No encrypted text file found!")

        elif choice == "5":
            encrypted_file = input("Enter encrypted filename: ")
            if os.path.exists(encrypted_file):
                output_name = input("Enter output filename (or press enter for auto): ")
                output_name = output_name if output_name else None
                print("🔄 Decrypting file...")
                decrypt_file(encrypted_file, "private_key.pem", output_name)
            else:
                print("❌ Encrypted file not found!")

        elif choice == "6":
            break

        else:
            print("❌ Invalid option")


if __name__ == "__main__":
    main()