from pathlib import Path

root = Path(__file__).resolve().parent

def founder_image():
    image = root/'ashish-mehta-founder-transparent.png'
    with image.open('rb') as source:
        header = source.read(24)
    if header[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('Founder portrait must be a PNG')
    width = int.from_bytes(header[16:20], 'big')
    height = int.from_bytes(header[20:24], 'big')
    return (f'<img src="../about-us/{image.name}" width="{width}" height="{height}" '
            'alt="Ashish Mehta, Founder of Digital Hope Media" loading="lazy" decoding="async">')
