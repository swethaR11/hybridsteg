from hill_cipher import encrypt, decrypt
from sdes import encrypt_text, decrypt_text
from steganography import hide_data, extract_data


# ==========================================
# 1. HILL CIPHER
# ==========================================

plain = "HELLO"

matrix = [
    [3, 3],
    [2, 5]
]

hill_encrypted = encrypt(
    plain,
    matrix
)

print("========== HILL CIPHER ==========")
print("Plain Text :", plain)
print("Encrypted  :", hill_encrypted)


hill_decrypted = decrypt(
    hill_encrypted,
    matrix
)

print("Decrypted  :", hill_decrypted)


# ==========================================
# 2. S-DES
# ==========================================

key = "1010000010"

sdes_encrypted, padding = encrypt_text(
    hill_encrypted,
    key
)

print()
print("========== S-DES ==========")
print("Input      :", hill_encrypted)
print("Encrypted  :", sdes_encrypted)


sdes_decrypted = decrypt_text(
    sdes_encrypted,
    key,
    padding
)

print("Decrypted  :", sdes_decrypted)


# ==========================================
# 3. STEGANOGRAPHY
# ==========================================

print()
print("========== STEGANOGRAPHY ==========")

with open("test.png", "rb") as f:

    # We will use Pillow to read the image
    pass


from PIL import Image


image = Image.open(
    "test.png"
)

# Save a temporary copy because
# hide_data expects a file-like object

with open("test.png", "rb") as image_file:

    stego_image = hide_data(
        image_file,
        sdes_encrypted.encode()
    )


stego_image.save(
    "stego_test.png",
    "PNG"
)

print("Stego image created: stego_test.png")


# ==========================================
# 4. EXTRACT
# ==========================================

with open(
    "stego_test.png",
    "rb"
) as stego_file:

    extracted = extract_data(
        stego_file
    )


extracted_binary = extracted.decode()

print("Extracted:", extracted_binary)


# ==========================================
# 5. S-DES DECRYPT
# ==========================================

recovered_hill = decrypt_text(
    extracted_binary,
    key,
    padding
)

print()
print("Recovered Hill Text:", recovered_hill)


# ==========================================
# 6. HILL DECRYPT
# ==========================================

recovered_plain = decrypt(
    recovered_hill,
    matrix
)

print("Recovered Plain Text:", recovered_plain)