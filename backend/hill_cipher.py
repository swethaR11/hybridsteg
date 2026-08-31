import numpy as np
import math


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# Hexadecimal characters:
# 0-9 A-F
#
# We map them to A-P so Hill Cipher can process them.
HEX_TO_LETTER = {
    "0": "A",
    "1": "B",
    "2": "C",
    "3": "D",
    "4": "E",
    "5": "F",
    "6": "G",
    "7": "H",
    "8": "I",
    "9": "J",
    "A": "K",
    "B": "L",
    "C": "M",
    "D": "N",
    "E": "O",
    "F": "P"
}

LETTER_TO_HEX = {
    value: key
    for key, value in HEX_TO_LETTER.items()
}


# ==========================================
# MODULAR INVERSE
# ==========================================

def mod_inverse(a, m):

    a = a % m

    for x in range(1, m):

        if (a * x) % m == 1:
            return x

    raise ValueError(
        f"No modular inverse exists for {a} modulo {m}."
    )


# ==========================================
# MATRIX MODULAR INVERSE
# ==========================================

def matrix_mod_inverse(matrix, modulus=26):

    matrix = np.array(
        matrix,
        dtype=int
    )

    n = matrix.shape[0]

    if n not in [2, 3]:

        raise ValueError(
            "Hill matrix must be 2x2 or 3x3."
        )

    determinant = round(
        np.linalg.det(matrix)
    )

    determinant = int(
        determinant % modulus
    )

    if math.gcd(
        determinant,
        modulus
    ) != 1:

        raise ValueError(
            "Hill matrix is not invertible modulo 26."
        )

    determinant_inverse = mod_inverse(
        determinant,
        modulus
    )

    # --------------------------------------
    # 2 x 2
    # --------------------------------------

    if n == 2:

        a = matrix[0][0]
        b = matrix[0][1]
        c = matrix[1][0]
        d = matrix[1][1]

        adjugate = np.array([
            [d, -b],
            [-c, a]
        ])

    # --------------------------------------
    # 3 x 3
    # --------------------------------------

    else:

        cofactors = np.zeros(
            (3, 3),
            dtype=int
        )

        for row in range(3):

            for col in range(3):

                minor = np.delete(
                    np.delete(
                        matrix,
                        row,
                        axis=0
                    ),
                    col,
                    axis=1
                )

                minor_det = round(
                    np.linalg.det(minor)
                )

                cofactors[row][col] = (
                    (-1) ** (row + col)
                ) * minor_det

        adjugate = cofactors.T

    inverse = (
        determinant_inverse *
        adjugate
    ) % modulus

    return inverse.astype(int)


# ==========================================
# TEXT → A-P REPRESENTATION
# ==========================================

def encode_text(text):

    """
    Convert normal text into A-P characters.

    Example:

        Hello!

    is first converted to UTF-8 bytes,
    then hexadecimal,
    then each hex character is mapped
    to A-P.

    This allows Hill Cipher to process
    spaces, numbers and punctuation.
    """

    data = text.encode("utf-8")

    hex_text = data.hex().upper()

    encoded = "".join(
        HEX_TO_LETTER[ch]
        for ch in hex_text
    )

    return encoded


# ==========================================
# A-P REPRESENTATION → TEXT
# ==========================================

def decode_text(encoded):

    """
    Convert A-P representation back
    into the original UTF-8 text.
    """

    hex_text = "".join(
        LETTER_TO_HEX[ch]
        for ch in encoded
    )

    try:

        data = bytes.fromhex(
            hex_text
        )

        return data.decode("utf-8")

    except Exception:

        raise ValueError(
            "Unable to decode the recovered text."
        )


# ==========================================
# HILL ENCRYPTION
# ==========================================

def encrypt(text, matrix):

    matrix = np.array(
        matrix,
        dtype=int
    )

    size = len(matrix)

    if size not in [2, 3]:

        raise ValueError(
            "Hill matrix must be 2x2 or 3x3."
        )

    # Convert original text to A-P
    clean_text = encode_text(text)

    if not clean_text:

        raise ValueError(
            "Text cannot be empty."
        )

    numbers = [
        ALPHABET.index(char)
        for char in clean_text
    ]

    # --------------------------------------
    # Padding
    # --------------------------------------

    padding_count = (
        size -
        (len(numbers) % size)
    ) % size

    for _ in range(padding_count):

        numbers.append(23)  # X

    # --------------------------------------
    # Hill encryption
    # --------------------------------------

    result = []

    for i in range(
        0,
        len(numbers),
        size
    ):

        block = np.array(
            numbers[
                i:i + size
            ]
        )

        encrypted = (
            matrix.dot(block)
        ) % 26

        result.extend(
            encrypted.tolist()
        )

    return (
        "".join(
            ALPHABET[number]
            for number in result
        ),
        padding_count
    )


# ==========================================
# HILL DECRYPTION
# ==========================================

def decrypt(
    ciphertext,
    matrix,
    padding_count=0
):

    matrix = np.array(
        matrix,
        dtype=int
    )

    size = len(matrix)

    if size not in [2, 3]:

        raise ValueError(
            "Hill matrix must be 2x2 or 3x3."
        )

    # --------------------------------------
    # Calculate inverse matrix
    # --------------------------------------

    inverse_matrix = matrix_mod_inverse(
        matrix,
        26
    )

    # --------------------------------------
    # Convert ciphertext
    # --------------------------------------

    numbers = [
        ALPHABET.index(char)
        for char in ciphertext.upper()
        if char in ALPHABET
    ]

    if len(numbers) % size != 0:

        raise ValueError(
            "Invalid ciphertext length."
        )

    # --------------------------------------
    # Hill decryption
    # --------------------------------------

    result = []

    for i in range(
        0,
        len(numbers),
        size
    ):

        block = np.array(
            numbers[
                i:i + size
            ]
        )

        decrypted = (
            inverse_matrix.dot(block)
        ) % 26

        result.extend(
            decrypted.tolist()
        )

    # Convert numbers to A-P
    encoded_text = "".join(
        ALPHABET[number]
        for number in result
    )

    # Remove Hill padding
    if padding_count > 0:

        encoded_text = encoded_text[
            :-padding_count
        ]

    # Convert A-P back to original text
    return decode_text(
        encoded_text
    )