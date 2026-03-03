# CipherCom - Dual Cryptography Communication System

A Python-based client-server application that implements secure messaging using two cryptographic algorithms: a custom 52-letter shift cipher and DES encryption.

## 🚀 Features

- **Dual Algorithm Support**: Choose between shift cipher or DES encryption
- **Client-Server Architecture**: TCP-based communication protocol
- **Secure Key Exchange**: Mathematical key derivation for shift cipher
- **Real-time Encryption/Decryption**: Live demonstration of cryptographic processes
- **Interactive CLI**: User-friendly command-line interface

## 📋 Requirements

- Python 3.7+
- Standard library modules only (no external dependencies)

## 🛠️ Installation

1. Clone this repository:
```bash
git clone https://github.com/shazimjaved/crypto-messaging.git
cd crypto-messaging
```

2. Ensure all Python files are in the same directory:
   - `server.py` - TCP server implementation
   - `client.py` - TCP client implementation  
   - `des.py` - DES encryption implementation
   - `cipher52.py` - 52-letter shift cipher implementation
   - `test_input.txt` - Sample hex data for DES testing

## 🎮 Usage

### Starting the Server

Open a terminal and run:
```bash
python server.py --host 127.0.0.1 --port 5000
```

The server will:
- Listen for a single client connection
- Offer algorithm options (Shift cipher or DES)
- Handle encrypted message decryption
- Display (ciphertext, plaintext) pairs

### Connecting the Client

Open another terminal and run:
```bash
python client.py --host 127.0.0.1 --port 5000
```

The client will:
- Connect to the server
- Choose between two algorithms:
  1. **Shift Cipher**: Encrypt/decrypt alphabetic messages
  2. **DES**: Process hexadecimal data from files

### Algorithm Details

#### 1. Shift Cipher Mode
- Uses shared parameters: `a=250`, `b=479`
- Key derivation: `k' = (a*k + b) mod 52`
- Client generates random `k` (1-1,000,000)
- Only accepts letters A-Z, a-z (no spaces or numbers)
- Shows (plaintext, ciphertext) before transmission

#### 2. DES Mode
- Uses shared key: `C30950FA36CF58CF` (hexadecimal)
- Reads hexadecimal data from files
- Each line must be a multiple of 64 bits (16, 32, or 48 hex chars)
- Processes entire files line by line

## 📁 File Structure

```
crypto-messaging/
├── server.py              # Main server implementation
├── client.py              # Main client implementation  
├── des.py                 # DES encryption algorithm
├── cipher52.py            # 52-letter shift cipher
├── test_input.txt         # Sample DES test data
└── README.md              # This file
```

## 🔐 Cryptographic Details

### Shift Cipher
- **Alphabet**: 52 letters (A-Z, a-z)
- **Key Space**: 1-1,000,000 (client-generated)
- **Shared Parameters**: a=250, b=479
- **Key Derivation**: k' = (250*k + 479) mod 52

### DES Implementation
- **Algorithm**: Standard DES with custom tables
- **Key**: C30950FA36CF58CF (128-bit hex)
- **Block Size**: 64 bits
- **Input Format**: Hexadecimal strings

## 🌐 Communication Protocol

```
Server: OPTIONS
Client: CHOICE:<1|2>
[If Shift Cipher]
Client: K:<k>
Client: MSG:<ciphertext>
Server: ACK
[If DES]
Client: MSG:<ciphertext>
Server: ACK
Client: QUIT (to disconnect)
```

## 🧪 Testing

### Shift Cipher Test
1. Start server and connect client
2. Choose option 1 (Shift cipher)
3. Enter alphabetic messages
4. Observe encryption/decryption in real-time

### DES Test
1. Prepare a file with hex data (multiple of 64 bits)
2. Start server and connect client  
3. Choose option 2 (DES)
4. Enter filename when prompted
5. Watch batch processing of hex data

## 📊 Example Session

```
[Server] Listening on 127.0.0.1:5000 (accepts 1 client)
[Server] Client connected from 127.0.0.1:54321
[Server] Sent algorithm options to client
[Client] Connected to 127.0.0.1:5000
[Client] Received algorithm options from server
1. Shift cipher
2. DES
Choose algorithm (1 or 2): 1
[Client] Chosen: Shift cipher
[Client] Generated k=123456; derived k'=25 (non-zero)
Enter plaintext (letters only) or QUIT: HelloWorld
(plaintext, ciphertext) = (HelloWorld, <encrypted_text>)
(ciphertext, plaintext) = (<encrypted_text>, HelloWorld)
[Client] ACK received.
```