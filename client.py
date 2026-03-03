"""
Client.py (TCP) - Shift Cipher and DES - Programming Project 2

To run this program :
  1. First start the server in a separate PowerShell window:
      python server.py --host 127.0.0.1 --port 5000
  2. Then run the client in another PowerShell:
      python client.py --host 127.0.0.1 --port 5000

I used VS Code for development.

Important information:
   The server accepts only one client connection
   For shift cipher: a=250 and b=479 are our shared values
   For DES: we use the shared key C30950FA36CF58CF (in hex)
   The server will ask you to choose between two algorithms
  How it works:
     Shift cipher: I pick a random k (1..1,000,000) and calculate:
        k' = (a*k + b) mod 52
      I keep trying until k' is not zero
     DES: I read a file that contains hexadecimal data
   Before sending each message, I show (plaintext, ciphertext)
   Type QUIT or exit to close the program

File Requirements:
test_input.txt: You need this file for DES testing
     It should contain lines of hexadecimal numbers
     Each line must be a multiple of 64 bits like 16, 32, 48 hex chars
     Example: 0000000000000000, 211ACB937827FC63, etc.

How the communication works:
  Server sends: OPTIONS
  Client replies: CHOICE:<1 or 2> (1 for shift cipher, 2 for DES)
  If shift cipher: Client sends K:<k>, then MSG:<ciphertext>
  If DES: Client sends MSG:<ciphertext>
  Client can send: QUIT anytime
  Server replies with: ACK after each message
"""

from __future__ import annotations

import argparse
import random
import socket
from typing import Optional

from cipher52 import encrypt, is_letters_only
from des import encrypt_hex


A = 250
B = 479
MOD = 52


def derive_k_prime(k: int) -> int:
    # Formula from the sheet: k' = (a*k + b) mod 52  (a=250, b=479)
    return (A * k + B) % MOD


def recv_line(conn: socket.socket, buf: bytearray) -> Optional[str]:
    while True:
        nl = buf.find(b"\n")
        if nl != -1:
            line = bytes(buf[:nl])
            del buf[: nl + 1]
            return line.decode("utf-8", errors="replace").rstrip("\r")
        chunk = conn.recv(4096)
        if not chunk:
            return None
        buf.extend(chunk)


def read_hex_file(filename: str) -> list[str]:
    """Read hexadecimal data from file and return list of lines."""
    try:
        with open(filename, 'r') as f:
            lines = [line.strip().replace(" ", "") for line in f.readlines() if line.strip()]
        return lines
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return []
    except Exception as e:
        print(f"Error reading file: {e}")
        return []


def main() -> int:
    parser = argparse.ArgumentParser(description="TCP client for 52-letter shift cipher and DES.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((args.host, args.port))
        print(f"[Client] Connected to {args.host}:{args.port}")

        buf = bytearray()
        
        # Receive OPTIONS from server
        options = recv_line(s, buf)
        if options != "OPTIONS":
            print(f"[Client] Error: expected OPTIONS, got {options!r}")
            return 1
        
        print("[Client] Received algorithm options from server")
        print("1. Shift cipher")
        print("2. DES")
        
        # Get user choice
        while True:
            try:
                choice = int(input("Choose algorithm (1 or 2): ").strip())
                if choice in [1, 2]:
                    break
                else:
                    print("Please enter 1 or 2.")
            except ValueError:
                print("Please enter a valid number (1 or 2).")
        
        algorithm = "Shift cipher" if choice == 1 else "DES"
        print(f"[Client] Chosen: {algorithm}")
        
        # Send choice to server
        s.sendall(f"CHOICE:{choice}\n".encode("utf-8"))

        k_prime = None
        if choice == 1:
            # Shift cipher mode - generate and send key
            while True:
                k = random.randint(1, 1_000_000)
                k_prime = derive_k_prime(k)
                if k_prime != 0:
                    break

            print(f"[Client] Generated k={k}; derived k'={k_prime} (non-zero)")
            s.sendall(f"K:{k}\n".encode("utf-8"))

        while True:
            if choice == 1:
                # Shift cipher mode
                plaintext = input("Enter plaintext (letters only) or QUIT: ").strip()
                if plaintext.upper() in {"QUIT", "EXIT"}:
                    s.sendall(b"QUIT\n")
                    print("[Client] Sent QUIT. Closing.")
                    return 0

                if not plaintext:
                    print("Error: Please enter at least one letter (A-Z, a-z).")
                    continue

                if not is_letters_only(plaintext):
                    print("Error: Please only use letters (A-Z, a-z). Spaces and numbers are not allowed.")
                    continue

                ciphertext = encrypt(plaintext, k_prime)
                
            else:
                # DES mode
                filename = input("Enter filename with hex data (or QUIT): ").strip()
                if filename.upper() in {"QUIT", "EXIT"}:
                    s.sendall(b"QUIT\n")
                    print("[Client] Sent QUIT. Closing.")
                    return 0

                lines = read_hex_file(filename)
                if not lines:
                    continue

                # Process each line and send as separate messages
                for line in lines:
                    try:
                        ciphertext = encrypt_hex(line)
                        
                        # display: (plaintext, ciphertext) before transmit
                        print(f"(plaintext, ciphertext) = ({line}, {ciphertext})")
                        
                        s.sendall(f"MSG:{ciphertext}\n".encode("utf-8"))
                        
                        ack = recv_line(s, buf)
                        if ack is None:
                            print("[Client] Server disconnected.")
                            return 0
                        if ack != "ACK":
                            print(f"[Client] Warning: expected ACK, got {ack!r}")
                        else:
                            print("[Client] ACK received.")
                    except Exception as e:
                        print(f"Error processing line '{line}': {e}")
                        continue
                
                continue

            # For shift cipher - send single message
            # display: (plaintext, ciphertext) before transmit
            print(f"(plaintext, ciphertext) = ({plaintext}, {ciphertext})")

            s.sendall(f"MSG:{ciphertext}\n".encode("utf-8"))

            ack = recv_line(s, buf)
            if ack is None:
                print("[Client] Server disconnected.")
                return 0
            if ack != "ACK":
                print(f"[Client] Warning: expected ACK, got {ack!r}")
            else:
                print("[Client] ACK received.")


if __name__ == "__main__":
    raise SystemExit(main())


