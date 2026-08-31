
from PIL import Image
import struct


MAGIC = b"STGCRYPT"


def int_to_bits(number):
    return format(number, "032b")


def bits_to_int(bits):
    return int(bits, 2)


def bytes_to_bits(data):
    return "".join(
        format(byte, "08b")
        for byte in data
    )


def bits_to_bytes(bits):

    result = bytearray()

    for i in range(
        0,
        len(bits),
        8
    ):

        byte = bits[
            i:i + 8
        ]

        if len(byte) == 8:
            result.append(
                int(byte, 2)
            )

    return bytes(result)


def hide_data(image_file, data):

    image = Image.open(
        image_file
    ).convert("RGB")

    pixels = list(
        image.getdata()
    )

    data_bytes = (
        MAGIC
        + struct.pack(
            ">I",
            len(data)
        )
        + data
    )

    bits = bytes_to_bits(
        data_bytes
    )

    capacity = (
        len(pixels) * 3
    )

    if len(bits) > capacity:
        raise ValueError(
            "Image is too small to hide this message."
        )

    new_pixels = []

    bit_index = 0

    for pixel in pixels:

        rgb = list(pixel)

        for channel in range(3):

            if bit_index < len(bits):

                rgb[channel] = (
                    rgb[channel] & 254
                ) | int(
                    bits[bit_index]
                )

                bit_index += 1

        new_pixels.append(
            tuple(rgb)
        )

    output = Image.new(
        "RGB",
        image.size
    )

    output.putdata(
        new_pixels
    )

    return output


def extract_data(image_file):

    image = Image.open(
        image_file
    ).convert("RGB")

    pixels = list(
        image.getdata()
    )

    bits = ""

    for pixel in pixels:

        for channel in pixel:

            bits += str(
                channel & 1
            )

    magic_bits = bytes_to_bits(
        MAGIC
    )

    if not bits.startswith(
        magic_bits
    ):

        raise ValueError(
            "No valid StegoCrypt data found."
        )

    length_start = len(
        magic_bits
    )

    length_end = (
        length_start + 32
    )

    data_length = bits_to_int(
        bits[
            length_start:length_end
        ]
    )

    data_start = length_end

    data_end = (
        data_start
        + data_length * 8
    )

    if data_end > len(bits):

        raise ValueError(
            "Corrupted or incomplete steganographic data."
        )

    data_bits = bits[
        data_start:data_end
    ]

    return bits_to_bytes(
        data_bits
    )