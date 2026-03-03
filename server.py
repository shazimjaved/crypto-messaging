"""
Server.py (TCP) - Shift Cipher and DES - Programming Project 2

To run this program :
  python server.py --host 127.0.0.1 --port 5000

I used VS Code for development.

Important information:
   This server only accepts one client connection
   For shift cipher: a=250 and b=479 are our shared values
   For DES: we use the shared key C30950FA36CF58CF (in hexadecimal)
   The server sends algorithm options to the client (1. Shift cipher, 2. DES)

How the communication works (each line ends with \n):
   Server sends: OPTIONS (1. Shift cipher, 2. DES)
   Client replies: CHOICE:<1|2>
   If shift cipher: Client sends: K:<k>
  Then for messages: MSG:<ciphertext>
  If DES:
  Client sends: MSG:<ciphertext>
  Client can send: QUIT anytime
  Server replies with: ACK after each MSG

"""

from __future__ import annotations

import argparse
import socket
from typing import Optional

from cipher52 import decrypt, is_letters_only
from des import decrypt_hex


A = 250
B = 479
MOD = 52


def derive_k_prime(k: int) -> int:
    # Formula from the sheet: k' = (a*k + b) mod 52  (a=250, b=479)
    return (A * k + B) % MOD


def recv_line(conn: socket.socket, buf: bytearray) -> Optional[str]:
    """
    Receive one newline-terminated line.
    """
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Single-client TCP server for 52-letter shift cipher.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((args.host, args.port))
        s.listen(1)
        print(f"[Server] Listening on {args.host}:{args.port} (accepts 1 client)")

        conn, addr = s.accept()
        with conn:
            print(f"[Server] Client connected from {addr[0]}:{addr[1]}")
            conn.settimeout(None)

            # Send algorithm options
            conn.sendall(b"OPTIONS\n")
            print("[Server] Sent algorithm options to client")

            buf = bytearray()
            choice_line = recv_line(conn, buf)
            if choice_line is None or not choice_line.startswith("CHOICE:"):
                print("[Server] Error: expected CHOICE:<1|2>. Closing.")
                return 1

            try:
                choice = int(choice_line[7:].strip())
                if choice not in [1, 2]:
                    raise ValueError
            except ValueError:
                print("[Server] Error: invalid choice. Closing.")
                return 1

            algorithm = "Shift cipher" if choice == 1 else "DES"
            print(f"[Server] Client chose: {algorithm}")

            k_prime = None
            if choice == 1:
                # Shift cipher mode - get key
                first = recv_line(conn, buf)
                if first is None or not first.startswith("K:"):
                    print("[Server] Error: expected handshake 'K:<k>' then newline. Closing.")
                    return 1

                try:
                    k = int(first[2:].strip())
                except ValueError:
                    print("[Server] Error: invalid K value. Closing.")
                    return 1

                k_prime = derive_k_prime(k)
                print(f"[Server] Received k={k}; derived k'={k_prime}")

            while True:
                line = recv_line(conn, buf)
                if line is None:
                    print("[Server] Client disconnected. Exiting.")
                    return 0

                if line == "QUIT":
                    print("[Server] Received QUIT. Closing connection and exiting.")
                    return 0

                if not line.startswith("MSG:"):
                    print(f"[Server] Ignoring unknown line: {line!r}")
                    continue

                ciphertext = line[4:]
                if not ciphertext:
                    print("[Server] Ignoring empty message.")
                    continue

                try:
                    if choice == 1:
                        # Shift cipher mode
                        if not is_letters_only(ciphertext):
                            print("[Server] Error: received non-letter ciphertext; ignoring message.")
                            continue
                        plaintext = decrypt(ciphertext, k_prime)
                    else:
                        # DES mode
                        plaintext = decrypt_hex(ciphertext)

                    # display: (ciphertext, plaintext) after receive and decrypt
                    print(f"(ciphertext, plaintext) = ({ciphertext}, {plaintext})")

                    conn.sendall(b"ACK\n")

                except Exception as e:
                    print(f"[Server] Error processing message: {e}")
                    continue


if __name__ == "__main__":
    raise SystemExit(main())


