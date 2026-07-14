from flask import Flask, render_template, request, send_file, jsonify
import os

app = Flask(__name__)

# Simpan kunci ke file
def simpan_kunci(public_key, private_key, filename='kunci.txt'):
    with open(filename, 'w') as f:
        f.write(f"{public_key[0]},{public_key[1]}\n")
        f.write(f"{private_key[0]},{private_key[1]}\n")

# Baca kunci dari file
def baca_kunci(filename='kunci.txt'):
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            lines = f.readlines()
            public_key = tuple(map(int, lines[0].strip().split(',')))
            private_key = tuple(map(int, lines[1].strip().split(',')))
        return public_key, private_key
    else:
        return None, None

# Fungsi enkripsi
def encrypt(public_key, text):
    return [pow(ord(char), public_key[0], public_key[1]) for char in text]

# Fungsi dekripsi
def decrypt(private_key, encrypted_text):
    return ''.join([chr(pow(char, private_key[0], private_key[1])) for char in encrypted_text])

# Route untuk halaman utama
@app.route('/')
def index():
    return render_template('index.html')

# Route untuk menghasilkan kunci
@app.route('/generate_keys', methods=['POST'])
def generate_keys():
    p, q = 61, 53
    n = p * q
    phi = (p - 1) * (q - 1)
    e = 17
    d = 2753
    public_key, private_key = (e, n), (d, n)
    simpan_kunci(public_key, private_key)
    return send_file('kunci.txt', as_attachment=True)

# Route untuk enkripsi
@app.route('/encrypt', methods=['POST'])
def handle_encrypt():
    text = request.form['text']
    public_key, _ = baca_kunci()
    if public_key is None:
        return jsonify({"error": "Kunci tidak ditemukan. Silakan buat kunci terlebih dahulu!"}), 400
    encrypted = encrypt(public_key, text)
    return jsonify({"encrypted": ' '.join(map(str, encrypted))})

# Route untuk dekripsi
@app.route('/decrypt', methods=['POST'])
def handle_decrypt():
    encrypted_text = request.form['encrypted_text']
    _, private_key = baca_kunci()
    if private_key is None:
        return jsonify({"error": "Kunci tidak ditemukan. Silakan buat kunci terlebih dahulu!"}), 400
    encrypted_numbers = list(map(int, encrypted_text.split()))
    decrypted = decrypt(private_key, encrypted_numbers)
    return jsonify({"decrypted": decrypted})

if __name__ == '__main__':
    app.run(debug=True)