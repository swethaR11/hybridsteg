
P10 = [
    3, 5, 2, 7, 4,
    10, 1, 9, 8, 6
]

P8 = [
    6, 3, 7, 4,
    8, 5, 10, 9
]

IP = [
    2, 6, 3, 1,
    4, 8, 5, 7
]

IP_INV = [
    4, 1, 3, 5,
    7, 2, 8, 6
]

EP = [
    4, 1, 2, 3,
    2, 3, 4, 1
]

P4 = [
    2, 4, 3, 1
]

S0 = [
    [1, 0, 3, 2],
    [3, 2, 1, 0],
    [0, 2, 1, 3],
    [3, 1, 3, 2]
]

S1 = [
    [0, 1, 2, 3],
    [2, 0, 1, 3],
    [3, 0, 1, 0],
    [2, 1, 0, 3]
]


def permute(bits, table):
    return "".join(
        bits[i - 1]
        for i in table
    )


def left_shift(bits, amount):
    return bits[amount:] + bits[:amount]


def xor(a, b):
    return "".join(
        "0" if x == y else "1"
        for x, y in zip(a, b)
    )


def generate_keys(key):

    if len(key) != 10 or any(
        c not in "01" for c in key
    ):
        raise ValueError(
            "S-DES key must be exactly 10 bits."
        )

    p10 = permute(key, P10)

    left = p10[:5]
    right = p10[5:]

    left = left_shift(left, 1)
    right = left_shift(right, 1)

    k1 = permute(
        left + right,
        P8
    )

    left = left_shift(left, 2)
    right = left_shift(right, 2)

    k2 = permute(
        left + right,
        P8
    )

    return k1, k2


def sbox_lookup(bits, sbox):

    row = int(
        bits[0] + bits[3],
        2
    )

    col = int(
        bits[1] + bits[2],
        2
    )

    return format(
        sbox[row][col],
        "02b"
    )


def fk(bits, key):

    left = bits[:4]
    right = bits[4:]

    expanded = permute(
        right,
        EP
    )

    xored = xor(
        expanded,
        key
    )

    left4 = xored[:4]
    right4 = xored[4:]

    sbox_output = (
        sbox_lookup(left4, S0)
        +
        sbox_lookup(right4, S1)
    )

    p4 = permute(
        sbox_output,
        P4
    )

    new_left = xor(
        left,
        p4
    )

    return new_left + right


def switch(bits):

    return bits[4:] + bits[:4]


def encrypt_block(bits, key):

    k1, k2 = generate_keys(key)

    bits = permute(
        bits,
        IP
    )

    bits = fk(
        bits,
        k1
    )

    bits = switch(bits)

    bits = fk(
        bits,
        k2
    )

    bits = permute(
        bits,
        IP_INV
    )

    return bits


def decrypt_block(bits, key):

    k1, k2 = generate_keys(key)

    bits = permute(
        bits,
        IP
    )

    bits = fk(
        bits,
        k2
    )

    bits = switch(bits)

    bits = fk(
        bits,
        k1
    )

    bits = permute(
        bits,
        IP_INV
    )

    return bits


def text_to_binary(text):

    return "".join(
        format(
            ord(char),
            "08b"
        )
        for char in text
    )


def binary_to_text(binary):

    result = ""

    for i in range(
        0,
        len(binary),
        8
    ):

        byte = binary[i:i + 8]

        if len(byte) == 8:
            result += chr(
                int(byte, 2)
            )

    return result


def encrypt_text(text, key):

    binary = text_to_binary(text)

    # Add padding information
    padding = (
        8 - len(binary) % 8
    ) % 8

    binary += "0" * padding

    result = ""

    for i in range(
        0,
        len(binary),
        8
    ):

        block = binary[
            i:i + 8
        ]

        result += encrypt_block(
            block,
            key
        )

    return result, padding


def decrypt_text(binary, key, padding):

    result = ""

    for i in range(
        0,
        len(binary),
        8
    ):

        block = binary[
            i:i + 8
        ]

        if len(block) == 8:

            result += decrypt_block(
                block,
                key
            )

    if padding:
        result = result[:-padding]

    return binary_to_text(result)