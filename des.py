"""
des.py - DES implementation for Programming Project 2

Shared key: C30950FA36CF58CF (hexadecimal)
"""

from __future__ import annotations

# DES tables from Wikipedia
IP = [
    58, 50, 42, 34, 26, 18, 10, 2,
    60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6,
    64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9, 1,
    59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5,
    63, 55, 47, 39, 31, 23, 15, 7
]

IP_INV = [
    40, 8, 48, 16, 56, 24, 64, 32,
    39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30,
    37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28,
    35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26,
    33, 1, 41, 9, 49, 17, 57, 25
]

E = [
    32, 1, 2, 3, 4, 5,
    4, 5, 6, 7, 8, 9,
    8, 9, 10, 11, 12, 13,
    12, 13, 14, 15, 16, 17,
    16, 17, 18, 19, 20, 21,
    20, 21, 22, 23, 24, 25,
    24, 25, 26, 27, 28, 29,
    28, 29, 30, 31, 32, 1
]

P = [
    16, 7, 20, 21,
    29, 12, 28, 17,
    1, 15, 23, 26,
    5, 18, 31, 10,
    2, 8, 24, 14,
    32, 4, 25, 22,
    3, 12, 17, 30,
    9, 16, 7, 11
]

PC1 = [
    57, 49, 41, 33, 25, 17, 9,
    1, 58, 50, 42, 34, 26, 18,
    10, 2, 59, 51, 43, 35, 27,
    19, 11, 3, 60, 52, 44, 36,
    63, 55, 47, 39, 31, 23, 15,
    7, 62, 54, 46, 38, 30, 22,
    14, 6, 61, 53, 45, 37, 29,
    21, 13, 5, 28, 20, 12, 4
]

PC2 = [
    14, 17, 11, 24, 1, 5,
    3, 28, 15, 6, 21, 10,
    23, 19, 12, 4, 26, 8,
    16, 7, 27, 20, 13, 2,
    41, 52, 31, 37, 47, 55,
    30, 40, 51, 45, 33, 48,
    44, 49, 39, 56, 34, 53,
    46, 42, 50, 36, 29, 32
]

S_BOXES = [
    # S1
    [
        [14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7],
        [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
        [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0],
        [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13]
    ],
    # S2
    [
        [15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10],
        [10, 0, 9, 14, 6, 3, 15, 5, 1, 2, 12, 11, 7, 10, 8, 4],
        [7, 6, 2, 1, 10, 8, 9, 5, 3, 14, 4, 15, 12, 11, 13, 0],
        [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12]
    ],
    # S3
    [
        [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
        [4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
        [13, 3, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
        [1, 9, 14, 0, 3, 6, 15, 5, 12, 2, 11, 10, 4, 8, 7, 13]
    ],
    # S4
    [
        [4, 11, 2, 14, 15, 0, 8, 13, 12, 1, 9, 7, 5, 10, 6, 3],
        [12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 4, 14, 7, 5, 11, 3],
        [7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
        [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9]
    ],
    # S5
    [
        [1, 2, 12, 4, 10, 6, 15, 3, 8, 11, 7, 14, 2, 13, 5, 0],
        [14, 13, 0, 15, 9, 8, 12, 4, 11, 2, 7, 1, 6, 5, 10, 3],
        [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13],
        [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12]
    ],
    # S6
    [
        [4, 11, 2, 14, 15, 0, 8, 13, 12, 1, 9, 7, 5, 10, 6, 3],
        [12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 4, 14, 7, 5, 11, 3],
        [7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
        [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9]
    ],
    # S7
    [
        [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
        [4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
        [13, 3, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
        [1, 9, 14, 0, 3, 6, 15, 5, 12, 2, 11, 10, 4, 8, 7, 13]
    ],
    # S8
    [
        [1, 2, 12, 4, 10, 6, 15, 3, 8, 11, 7, 14, 2, 13, 5, 0],
        [14, 13, 0, 15, 9, 8, 12, 4, 11, 2, 7, 1, 6, 5, 10, 3],
        [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13],
        [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12]
    ]
]

# Left shifts for key schedule
LEFT_SHIFTS = [1, 1, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]

SHARED_KEY = "C30950FA36CF58CF"


def hex_to_bits(hex_str: str) -> list[int]:
    """Convert hexadecimal string to list of bits."""
    hex_str = hex_str.strip()
    if len(hex_str) % 2 != 0:
        hex_str = hex_str.zfill(len(hex_str) + 1)
    
    bits = []
    for i in range(0, len(hex_str), 2):
        byte = int(hex_str[i:i+2], 16)
        for j in range(7, -1, -1):
            bits.append((byte >> j) & 1)
    return bits


def bits_to_hex(bits: list[int]) -> str:
    hex_str = ""
    for i in range(0, len(bits), 8):
        if i + 8 <= len(bits):
            byte = 0
            for j in range(8):
                byte = (byte << 1) | bits[i + j]
            hex_str += f"{byte:02X}"
    return hex_str


def permute(bits: list[int], table: list[int]) -> list[int]:
    return [bits[table[i] - 1] for i in range(len(table))]


def left_shift(bits: list[int], n: int) -> list[int]:
    """Left shift bits by n positions."""
    return bits[n:] + bits[:n]


def generate_subkeys(key_hex: str) -> list[list[int]]:
    """Generate 16 subkeys from the 64-bit key."""
    key_bits = hex_to_bits(key_hex)
    
    # Apply PC-1
    key_bits = permute(key_bits, PC1)
    
    # Split into C and D (28 bits each)
    c = key_bits[:28]
    d = key_bits[28:]
    
    subkeys = []
    for round_num in range(16):
        # Apply left shift
        shift = LEFT_SHIFTS[round_num]
        c = left_shift(c, shift)
        d = left_shift(d, shift)
        
        # Combine and apply PC-2
        cd = c + d
        subkey = permute(cd, PC2)
        subkeys.append(subkey)
    
    return subkeys


def s_box_substitution(bits: list[int]) -> list[int]:
    """Apply S-box substitution to 48-bit input."""
    result = []
    for i in range(8):
        # Get 6 bits for this S-box
        six_bits = bits[i*6:(i+1)*6]
        
        # Row is first and last bit
        row = (six_bits[0] << 1) | six_bits[5]
        # Column is middle 4 bits
        col = (six_bits[1] << 3) | (six_bits[2] << 2) | (six_bits[3] << 1) | six_bits[4]
        
        # Get value from S-box
        value = S_BOXES[i][row][col]
        
        # Convert to 4 bits
        result.extend([(value >> j) & 1 for j in range(3, -1, -1)])
    
    return result


def feistel(right: list[int], subkey: list[int]) -> list[int]:
    """Feistel function."""
    expanded = permute(right, E)
    
    # XOR with subkey
    xored = [expanded[i] ^ subkey[i] for i in range(48)]
    # Apply S-box substitution
    substituted = s_box_substitution(xored)
    # Apply permutation P
    return permute(substituted, P)


def encrypt_block(plaintext_bits: list[int], subkeys: list[list[int]]) -> list[int]:
    """Encrypt a 64-bit block using DES."""
    # Initial permutation
    bits = permute(plaintext_bits, IP)
    # Split into left and right halves
    left = bits[:32]
    right = bits[32:]
    # 16 rounds
    for round_num in range(16):
        new_right = [left[i] ^ feistel(right, subkeys[round_num])[i] for i in range(32)]
        left = right
        right = new_right
    # Final swap (left and right are swapped in last round)
    left, right = right, left
    # Final permutation
    final_bits = left + right
    return permute(final_bits, IP_INV)


def decrypt_block(ciphertext_bits: list[int], subkeys: list[list[int]]) -> list[int]:
    """Decrypt a 64-bit block using DES."""
    # Initial permutation
    bits = permute(ciphertext_bits, IP)
    # Split into left and right halves
    left = bits[:32]
    right = bits[32:]
    # 16 rounds (reverse order of subkeys)
    for round_num in range(15, -1, -1):
        new_right = [left[i] ^ feistel(right, subkeys[round_num])[i] for i in range(32)]
        left = right
        right = new_right
    # Final swap
    left, right = right, left
    # Final permutation
    final_bits = left + right
    return permute(final_bits, IP_INV)


def encrypt_hex(plaintext_hex: str, key_hex: str = SHARED_KEY) -> str:
    """Encrypt hexadecimal plaintext using DES."""
    subkeys = generate_subkeys(key_hex)
    
    # Pad to multiple of 64 bits (16 hex chars)
    while len(plaintext_hex) % 16 != 0:
        plaintext_hex += "00"
    
    ciphertext_hex = ""
    for i in range(0, len(plaintext_hex), 16):
        block = plaintext_hex[i:i+16]
        if len(block) < 16:
            block = block.ljust(16, '0')
        
        plaintext_bits = hex_to_bits(block)
        ciphertext_bits = encrypt_block(plaintext_bits, subkeys)
        ciphertext_hex += bits_to_hex(ciphertext_bits)
    
    return ciphertext_hex


def decrypt_hex(ciphertext_hex: str, key_hex: str = SHARED_KEY) -> str:
    """Decrypt hexadecimal ciphertext using DES."""
    subkeys = generate_subkeys(key_hex)
    
    plaintext_hex = ""
    for i in range(0, len(ciphertext_hex), 16):
        block = ciphertext_hex[i:i+16]
        if len(block) < 16:
            block = block.ljust(16, '0')
        
        ciphertext_bits = hex_to_bits(block)
        plaintext_bits = decrypt_block(ciphertext_bits, subkeys)
        plaintext_hex += bits_to_hex(plaintext_bits)
    
    return plaintext_hex
