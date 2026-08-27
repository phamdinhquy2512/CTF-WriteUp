# picoCTF 2021 - Very Very Very Hidden Write-up

| Metadata | Details |
| :--- | :--- |
| **Competition** | picoCTF 2021 |
| **Challenge** | Very very very Hidden |
| **Category** | Forensics |
| **Difficulty** | Hard |
| **Author** | Sara |
| **Files Provided** | `try_me.pcap` |

---

## I. Overview

The challenge requires analyzing a network packet capture file (`try_me.pcap`) to find a hidden flag by tracing downloaded objects, identifying steganographic data embedding, and reversing the concealed payload.

* **Hints**:
  1. *random queries?*
  2. *The flag will only be found once you reverse the hidden message.*
* **Goal**: Analyze the `.pcap` capture, extract suspicious image artifacts, reverse-engineer the embedded PowerShell steganography, and decrypt the flag.
* **Keyword**: Steganography, Least Significant Bit (LSB) technique
<div align="center">
  <img src="./figures/overview.png" width="600px" alt="Challenge Oveview">
  <br>
  <em>Challenge Oveview</em>
</div>

## II. Network Packet Analysis

1. **Traffic Inspection (`try_me.pcap`)**:
   - Inspecting the packet trace reveals various protocols: TLSv1.2, QUIC, DNS, mDNS, and plaintext **HTTP**.
    <div align="center">
    <img src="./figures/tryme_pcapfile.png" width="600px" alt="tryme">
    <br>
    <em>tryme.pcap</em>
    </div>

2. **Malicious Behavior - Http traffic**
    - Why: Plaintext transmit (no encryption), Good idea to explore what inside
   - Exporting HTTP Objects: Navigating in Wireshark via **File $\rightarrow$ Export Objects $\rightarrow$ HTTP** reveals two suspicious image files downloaded from an EC2 instance:
     - `duck.png` (Size: ~1284 KB)
     - `evil_duck.png` (Size: ~2497 KB)
    <div align="center">
    <img src="./figures/2ducks.jpg" width="600px" alt="downloaded images">
    <br>
    <em>downloaded images</em>
    </div>

3. **Artifact Comparison**:
   - Both images share the same dimensions, yet `evil_duck.png` is nearly twice as large while visibly showing degraded image quality, indicating **Image Steganography**.
    <div align="center">
    <img src="./figures/2_ducks.jpg" width="600px" alt="duck.png vs evil_duck.png">
    <br>
    <em>duck.png vs evil_duck.png.</em>
    </div>

4. **Continue exploring pcap file**
Website visited after downloading the evil image:
- teams.microsoft.com
- powershell.org
- font.googleapis.com
Trying to search "Powershell Steganography" on google, found: https://github.com/peewpw/Invoke-PSImage

Similarity: evil-kiwi.png
    <div align="center">
    <img src="./figures/github.jpg" width="600px" alt="Invoke-PSImage github">
    <br>
    <em>Invoke-PSImage github</em>
    </div>


Encrypt by **Least Significant Bits (LSB) Technique**
    <div align="center">
    <img src="./figures/github2.jpg" width="600px" alt="Invoke-PSImage github - LSB useage">
    <br>
    <em>Invoke-PSImage github - LSB useage</em>
    </div>

---

## III. Explaination of Steganography - Least Significant Bits (LSB) Encryption Technique 



### 1. Encoding Mechanism (LSB in B & G Channels)
`Invoke-PSImage - LSB Technique` embeds 1 byte of payload into each pixel by taking the **4 least significant bits (LSB)** of the **Blue (B)** channel and combining them with the **4 LSBs** of the **Green (G)** channel:

<div align="center">
  <img src="./figures/code.jpg" width="600px" alt="Testing LSB embedding results">
  <br>
  <em>Invoke-PSImage.ps1 on github repo (using B & G channel to hide payload)
</em>
</div>

**Example:**

* A PNG pixel is represented by $(R, G, B)$ channels, each with a value in the range of $(0 - 255)$
* **Example:** $G = 163 \text{ (decimal)} = 1010\ 0011 \text{ (8-bit)}$
* **Least Significant Bits (LSB) Embedding:**[cite: 3]
  1. Hide data in the last 4 bits: $G = 1010\ \mathbf{0011} \rightarrow 1010\ \mathbf{1100} \text{ (172)}$
  2. Combine with 4 bits of another color channel:
     $B = 1101\ \mathbf{0111} \rightarrow 1101\ \mathbf{0011}$ 
     $\rightarrow$ Forming 8 hidden bits: $\mathbf{1100\ 0011}$
> **Insight:** In this case, the color values of the $G$ and $B$ channels change very slightly (e.g., $163 \rightarrow 172$), making the differences between original and modified image difficult for human eyes but the modified image size increases significantly (almost doubling the original size). By this way, attacker can intergarate dangerous malware to target machine (such as window powershell command and then compromise the machine)


### 2. Local Reproduction & Testing LSB Encyption

Clone the [Invoke-PSImage] (https://github.com/peewpw/Invoke-PSImage) repository to the local machine, prepare `duck.png`, and execute the embedding command:

<div align="center">
  <img src="./figures/test1.png" width="600px" alt="Testing LSB embedding technique">
  <br>
  <em>Executing Invoke-PSImage to embed payload into duck.png.</em>
</div>


**Observation:** The generated image `duck2.png` is roughly twice as large as the original `duck.png`, confirming the behavior observed in the challenge artifact (`evil_duck.png`).
<div align="center">
  <img src="./figures/test2.jpg" width="600px" alt="Testing LSB embedding results">
  <br>
  <em>Output file size comparison after embedding.</em>
</div>


---

## IV. Decryption to find the flag

### Step 1: Extracting the Hidden Script 

Using Pillow (`PIL`), iterate through every pixel of `evil_duck.png` to recover the raw bytes. In `solve.py`, the script will:

* Read `evil_duck.png`.
* Extract the 4 least significant bits (LSB) from both the Blue and Green channels.
* Combine them to reconstruct 1 byte per pixel.
* Write the extracted bytes to `payload.txt`.

```python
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
```
After this, got `payload.txt` which is kind of PowerShell scripts, and target flag = string1 XOR string2:
<div align="center">
  <img src="./figures/payload.png" width="600px" alt="payload.txt">
  <br>
  <em>payload.txt</em>
</div>


### Step 2: XOR string1 vs string2 to get the flag
```python
s1 = b"replace with string1 in payload.txt"
s2 = b"replace with string2 in payload.txt"

flag = bytes([a ^ b for a, b in zip(s1, s2)])
print(f"[+] Flag: {flag.decode()}")[cite: 3]
```
After run this, got the final flag:
<div align="center">
  <img src="./figures/flag.jpg" width="600px" alt="Tflag">
  <br>
  <em>final flag</em>
</div>


## V. Lessons Learned

1. **Network Traffic Always Tells a Story**
   * Analyzing network traffic is a critical skill for a Cybersecurity Engineer.

2. **Be Careful While Downloading Anything from the Internet**
   * Files and images might conceal malicious payloads (e.g., weaponized PowerShell scripts).
   * Suspicious indicators include unusually large file sizes or unexpected degradation in visual quality.

3. **Common Steganography Techniques:**
   * **Least Significant Bit (LSB) Insertion:** Commonly applied to lossless formats like PNG.
   * **Discrete Cosine Transform (DCT):** Frequently utilized in lossy formats like JPEG.
   * **Header Manipulation / Covert Channels:** Concealing data within unused or optional network packet headers.