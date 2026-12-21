from pathlib import Path

root = Path(__file__).resolve().parent


def founder_image():
    image = root / 'ashish-mehta-founder.png'
    if not image.is_file():
        raise FileNotFoundError(image)
    return (f'<img src="../about-us/{image.name}" width="800" height="800" '
            'alt="Ashish Mehta, Founder of Digital Hope Media" loading="lazy" decoding="async">')
