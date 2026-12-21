"""
Validates and copies the bundled snowman.jpg to the output directory.
"""

os = __import__('os')
sys = __import__('sys')
json = __import__('json')

def parse_jpeg_dimensions(data):
    if len(data) < 4 or data[:2] != b'\xff\xd8':
        raise ValueError("Not a valid JPEG")
    
    i = 2
    length = len(data)
    
    while i < length:
        while i < length and data[i] != 0xff:
            i += 1
        while i < length and data[i] == 0xff:
            i += 1
        if i >= length:
            break
            
        marker = data[i]
        i += 1
        
        # Standalone markers with no length
        if marker in (0xd8, 0xd9, 0x01) or (0xd0 <= marker <= 0xd7):
            continue
            
        if i + 2 > length:
            raise ValueError("Truncated JPEG segment length")
            
        seg_len = (data[i] << 8) + data[i+1]
        if seg_len < 2:
            raise ValueError("Invalid segment length")
            
        # SOF0 (baseline) or SOF2 (progressive)
        if marker in (0xc0, 0xc2):
            if i + 1 + 5 > length:
                raise ValueError("Truncated SOF segment")
            # precision is at i+2, height at i+3..i+4, width at i+5..i+6
            h = (data[i+3] << 8) + data[i+4]
            w = (data[i+5] << 8) + data[i+6]
            return w, h
            
        i += seg_len
        
    raise ValueError("SOF marker not found in JPEG")

def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    script_dir = os.path.dirname(os.path.abspath(__file__))
    src_path = os.path.join(script_dir, 'snowman.jpg')
    
    with open(src_path, 'rb') as f:
        content = f.read()
        
    if not content.startswith(b'\xff\xd8') or not content.endswith(b'\xff\xd9'):
        raise ValueError("Invalid JPEG magic bytes")
        
    if len(content) > 1048576:
        raise ValueError("JPEG exceeds maximum size of 1MB")
        
    w, h = parse_jpeg_dimensions(content)
    if w > 1024 or h > 1024:
        raise ValueError(f"Dimensions {w}x{h} exceed maximum 1024x1024")
        
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'entry.png')
    
    with open(out_path, 'wb') as f:
        f.write(content)
        
    # Best effort to also write to /output/entry.png if out_dir != /output
    if out_dir != '/output':
        try:
            os.makedirs('/output', exist_ok=True)
            with open('/output/entry.png', 'wb') as f:
                f.write(content)
        except Exception:
            pass
            
    print(f"Saved {out_path} ({len(content)} bytes, {len(content) / 1024:.1f} KiB) with dimensions {w}x{h}")

if __name__ == '__main__':
    main()
