from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from hill_cipher import encrypt as hill_encrypt
from hill_cipher import decrypt as hill_decrypt

from sdes import encrypt_text as sdes_encrypt
from sdes import decrypt_text as sdes_decrypt

from steganography import hide_data
from steganography import extract_data

from io import BytesIO
import json
import base64


app = FastAPI(
    title="StegoCrypt API",
    description="Hill Cipher + S-DES + Steganography",
    version="1.0"
)


# ==========================================
# CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():

    return {
        "message": "StegoCrypt API is running",
        "status": "success"
    }


# ==========================================
# ENCRYPT
# ==========================================

@app.post("/encrypt")
async def encrypt_data(
    plaintext: str = Form(...),
    matrix: str = Form(...),
    sdes_key: str = Form(...),
    image: UploadFile = File(...)
):

    try:

        # ==================================
        # 1. Parse Hill Matrix
        # ==================================

        hill_matrix = json.loads(matrix)
        print("========== MATRIX DEBUG ==========")
        print("Matrix received from frontend:")
        print(hill_matrix)
        print("===================================")

        if len(hill_matrix) not in [2, 3]:
            raise ValueError(
                "Hill matrix must be 2x2 or 3x3."
            )

        if any(
            len(row) != len(hill_matrix)
            for row in hill_matrix
        ):
            raise ValueError(
                "Hill matrix must be square."
            )


        # ==================================
        # 2. Hill Cipher
        # ==================================

        hill_result, hill_padding = hill_encrypt(
            plaintext,
            hill_matrix
            )
        print("========== ENCRYPT DEBUG ==========")
        print("Original plaintext:")
        print(plaintext)

        print("Hill encrypted:")
        print(hill_result)

        print("Hill padding:")
        print(hill_padding)


        # ==================================
        # 3. S-DES
        # ==================================

        sdes_result, padding = sdes_encrypt(
            hill_result,
            sdes_key
        )
        print("S-DES encrypted:")
        print(sdes_result)

        print("S-DES padding:")
        print(padding)

        print("===================================")


        # ==================================
        # 4. Create Payload
        # ==================================

        payload = json.dumps({
            "data": sdes_result,
            "padding": padding,
            "hill_padding": hill_padding
            }).encode()


        # ==================================
        # 5. Read Image
        # ==================================

        image_data = await image.read()

        image_stream = BytesIO(
            image_data
        )


        # ==================================
        # 6. Steganography
        # ==================================

        stego_image = hide_data(
            image_stream,
            payload
        )


        # ==================================
        # 7. Convert Image → PNG bytes
        # ==================================

        output = BytesIO()

        stego_image.save(
            output,
            format="PNG"
        )

        image_bytes = output.getvalue()


        # ==================================
        # 8. Convert PNG → Base64
        # ==================================

        image_base64 = base64.b64encode(
            image_bytes
        ).decode("utf-8")


        # ==================================
        # 9. Return Everything
        # ==================================

        return {

            "success": True,

            "hill_result": hill_result,

            "sdes_result": sdes_result,

            "padding": padding,

            "image": image_base64,

            "message": "Encryption completed successfully."

        }


    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


# ==========================================
# DECRYPT
# ==========================================

@app.post("/decrypt")
async def decrypt_data(

    image: UploadFile = File(...),

    sdes_key: str = Form(...),

    matrix: str = Form(...)

):

    try:

        # ----------------------------------
        # 1. Parse Hill Matrix
        # ----------------------------------

        hill_matrix = json.loads(matrix)
        print("========== DECRYPT MATRIX DEBUG ==========")
        print("Matrix received from frontend:")
        print(hill_matrix)
        print("==========================================")

        if len(hill_matrix) not in [2, 3]:
            raise ValueError(
                "Hill matrix must be 2x2 or 3x3."
            )

        if any(
            len(row) != len(hill_matrix)
            for row in hill_matrix
        ):
            raise ValueError(
                "Hill matrix must be square."
            )


        # ----------------------------------
        # 2. Read Stego Image
        # ----------------------------------

        image_data = await image.read()

        image_stream = BytesIO(
            image_data
        )


        # ----------------------------------
        # 3. Extract Hidden Data
        # ----------------------------------

        extracted = extract_data(
            image_stream
        )


        # ----------------------------------
        # 4. Decode Payload
        # ----------------------------------

        payload = json.loads(
            extracted.decode()
        )

        sdes_result = payload["data"]

        padding = payload["padding"]

        # Get Hill Cipher padding
        hill_padding = payload.get(
            "hill_padding",
            0
        )


        # ----------------------------------
        # 5. S-DES Decryption
        # ----------------------------------

        hill_result = sdes_decrypt(
            sdes_result,
            sdes_key,
            padding
        )
        print("========== DECRYPT DEBUG ==========")
        print("S-DES encrypted data:")
        print(sdes_result)

        print("After S-DES decryption:")
        print(hill_result)

        print("Hill padding:")
        print(hill_padding) 


        # ----------------------------------
        # 6. Hill Cipher Decryption
        # ----------------------------------
        hill_padding = payload["hill_padding"]

        plaintext = hill_decrypt(
            hill_result,
            hill_matrix,
            hill_padding
        )
        print("After Hill decryption:")
        print(plaintext)

        print("===================================")


        # ----------------------------------
        # 7. Return Result
        # ----------------------------------

        return {

            "success": True,

            "plaintext": plaintext,

            "hill_encrypted": hill_result,

            "message":
                "Message decrypted successfully."

        }


    except Exception as e:

        raise HTTPException(

            status_code=400,

            detail=str(e)

        )


    