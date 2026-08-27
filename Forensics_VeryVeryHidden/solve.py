
# ==============================================================================
# Step 1: Extract hidden payload from the image (LSB technique)
# Run Step 1 first to generate 'payload.txt'. Once generated, uncomment Step 2.
# ==============================================================================
from PIL import Image

im = Image.open("evil_duck.png")
width, height = im.size

data = []
for y in range(height):
    for x in range(width):
        r, g, b = im.getpixel((x, y))[:3]
        # Extract 4 LSBs from Blue (high nibble) and 4 LSBs from Green (low nibble)
        data.append(((b & 0xF) << 4) | (g & 0xF))

with open("payload.txt", "wb") as f:
    f.write(bytes(data))


# ==============================================================================
# Step 2: Decrypt flag from the extracted PowerShell script
# Extract $string1 and $string2 from 'payload.txt' and perform XOR decryption.
# ==============================================================================
s1 = b"replace with string1 in payload.txt"
s2 = b"replace with string2 in payload.txt"

flag = bytes([a ^ b for a, b in zip(s1, s2)])
print(f"[+] Flag: {flag.decode()}")[cite: 3]