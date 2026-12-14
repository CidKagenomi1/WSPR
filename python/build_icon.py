from pathlib import Path
from PIL import Image, ImageDraw


def build_wspr_icon() -> tuple[Path, Path]:
    """Generate a high-resolution WSPR app icon (.png and multi-size .ico)."""
    root_dir = Path(__file__).resolve().parent.parent
    assets_dir = root_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    # Draw at 4x supersampled resolution (1024x1024) for crisp anti-aliasing
    size = 1024
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    # Dark slate rounded square badge (#0f172a) with subtle royal blue border (#2563eb)
    margin = 48
    badge_box = (margin, margin, size - margin, size - margin)
    draw.rounded_rectangle(
        badge_box,
        radius=210,
        fill=(15, 23, 42, 255),
        outline=(37, 99, 235, 255),
        width=22,
    )

    # Inner subtle blue border rim (solid blended color on #0f172a -> #1d3566)
    inner_box = (margin + 36, margin + 36, size - margin - 36, size - margin - 36)
    draw.rounded_rectangle(
        inner_box,
        radius=176,
        outline=(29, 53, 102, 255),
        width=10,
    )

    # Subtle slate-blue glow pill behind W (solid blended color on #0f172a -> #182b56)
    draw.ellipse((240, 660, 784, 830), fill=(24, 43, 86, 255))

    # Stylized Fountain Pen Nib pointing diagonally (top-right to center-top)
    # Nib outer diamond-shield shape centered in upper half
    nib_poly = [
        (512, 170),  # sharp nib tip
        (650, 355),  # right shoulder
        (590, 495),  # right collar top
        (434, 495),  # left collar top
        (374, 355),  # left shoulder
    ]
    draw.polygon(nib_poly, fill=(37, 99, 235, 255), outline=(226, 232, 240, 255))

    # Crisp white nib highlight edge
    draw.line(nib_poly + [nib_poly[0]], fill=(241, 245, 249, 255), width=16, joint="curve")

    # Nib collar bar
    draw.rounded_rectangle(
        (414, 488, 610, 540),
        radius=18,
        fill=(248, 250, 252, 255),
        outline=(37, 99, 235, 255),
        width=10,
    )

    # Fountain pen slit & breather hole
    draw.line([(512, 185), (512, 370)], fill=(15, 23, 42, 255), width=14)
    draw.ellipse((486, 352, 538, 404), fill=(248, 250, 252, 255), outline=(15, 23, 42, 255), width=10)

    # Bold "W" monogram below the nib with smooth rounded pen strokes
    w_points = [
        (235, 600),
        (345, 815),
        (512, 650),
        (679, 815),
        (789, 600),
    ]
    draw.line(w_points, fill=(248, 250, 252, 255), width=56, joint="curve")
    # Rounded end caps on the "W" strokes
    for pt in w_points:
        r = 28
        draw.ellipse((pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r), fill=(248, 250, 252, 255))

    # Subtle blue ink flourish line under the "W"
    draw.line([(295, 868), (729, 868)], fill=(59, 130, 246, 255), width=20)
    draw.ellipse((285, 858, 305, 878), fill=(59, 130, 246, 255))
    draw.ellipse((719, 858, 739, 878), fill=(59, 130, 246, 255))

    # Downsample to 256x256 and export PNG + multi-size ICO
    icon_256 = canvas.resize((256, 256), Image.Resampling.LANCZOS)
    png_path = assets_dir / "icon.png"
    ico_path = assets_dir / "icon.ico"

    icon_256.save(png_path, format="PNG")
    icon_256.save(
        ico_path,
        format="ICO",
        sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
    )
    return png_path, ico_path


if __name__ == "__main__":
    png_out, ico_out = build_wspr_icon()
    print(f"Generated: {png_out}")
    print(f"Generated: {ico_out}")
