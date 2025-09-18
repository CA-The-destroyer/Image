import os, math, glob, argparse, datetime
from PIL import Image, ImageDraw, ImageFont

def parse_args():
    p = argparse.ArgumentParser(description="Pack as many images as possible onto a single 8.5x11 tear sheet.")
    p.add_argument("--input", "-i", default=".", help="Input folder with images")
    p.add_argument("--output", "-o", default=None, help="Output filename (without extension). Defaults to tear_sheet_<timestamp>")
    p.add_argument("--dpi", type=int, default=300, help="Page DPI (300 for print-quality)")
    p.add_argument("--margin_in", type=float, default=0.25, help="Page margin (inches) on all sides")
    p.add_argument("--padding_px", type=int, default=12, help="Padding between thumbnails (pixels)")
    p.add_argument("--bg", default="#FFFFFF", help="Background color (e.g., #FFFFFF)")
    p.add_argument("--title", default="", help="Optional title to render at top")
    p.add_argument("--font_size", type=int, default=28, help="Title font size (pixels)")
    p.add_argument("--max_cols", type=int, default=16, help="Upper bound on columns to consider")
    p.add_argument("--min_images", type=int, default=1, help="Require at least this many images to proceed")
    p.add_argument("--ext", default="png", choices=["png","jpg","jpeg"], help="Raster output format")
    return p.parse_args()

def load_images(folder):
    exts = ("*.png","*.jpg","*.jpeg","*.webp","*.bmp","*.tif","*.tiff")
    files = []
    for e in exts:
        files.extend(glob.glob(os.path.join(folder, e)))
    files = sorted(files)
    images = []
    for f in files:
        try:
            im = Image.open(f).convert("RGB")
            images.append((f, im))
        except Exception:
            # skip unreadable files
            pass
    return images

def choose_grid(n, page_w, page_h, margin, padding, title_h=0):
    """
    Try both portrait and landscape to maximize thumbnail size while fitting all images on one page.
    Returns: (orientation, cols, rows, inner_w, inner_h, cell_w, cell_h, thumb_w, thumb_h)
    """
    results = []
    for orient in ("portrait","landscape"):
        if orient == "portrait":
            W, H = page_w, page_h
        else:
            W, H = page_h, page_w

        inner_w = W - 2*margin
        inner_h = H - 2*margin - title_h

        # guard
        if inner_w <= 50 or inner_h <= 50:
            continue

        best = None
        # iterate over possible columns (1..min(n, max_cols))
        for cols in range(1, min(n, 64)+1):
            rows = math.ceil(n / cols)
            # total padding across grid: (cols+1)*padding horizontally, (rows+1)*padding vertically
            total_pad_w = (cols + 1) * padding
            total_pad_h = (rows + 1) * padding
            cell_w = (inner_w - total_pad_w) / cols
            cell_h = (inner_h - total_pad_h) / rows
            if cell_w <= 1 or cell_h <= 1:
                continue
            # thumbnails fit within each cell (we'll fit to cell while preserving aspect ratio later)
            thumb_size_metric = min(cell_w, cell_h)  # maximize the limiting dimension
            candidate = (thumb_size_metric, cols, rows, inner_w, inner_h, cell_w, cell_h)
            if (best is None) or (candidate[0] > best[0]):
                best = candidate

        if best:
            thumb_metric, cols, rows, inner_w, inner_h, cell_w, cell_h = best
            results.append((orient, cols, rows, inner_w, inner_h, cell_w, cell_h, thumb_metric))

    if not results:
        return None
    # pick orientation yielding largest limiting thumb dimension
    results.sort(key=lambda x: x[-1], reverse=True)
    orient, cols, rows, inner_w, inner_h, cell_w, cell_h, _ = results[0]

    # we don't know aspect ratios yet; set nominal thumb sizes as cell size (actual fit per-image later)
    return (orient, cols, rows, inner_w, inner_h, cell_w, cell_h)

def main():
    args = parse_args()

    # Page size US Letter 8.5x11 inches
    page_in_w, page_in_h = 8.5, 11.0
    page_px_w = int(round(page_in_w * args.dpi))
    page_px_h = int(round(page_in_h * args.dpi))
    margin_px = int(round(args.margin_in * args.dpi))

    images = load_images(args.input)
    n = len(images)
    if n < args.min_images:
        print(f"No images found (need at least {args.min_images}). Folder: {args.input}")
        return

    # Title height (reserve space if title provided)
    title_h = 0
    if args.title.strip():
        # conservative title band to guarantee fit (font ascent etc.)
        title_h = int(args.font_size * 2.0)

    choice = choose_grid(
        n=n,
        page_w=page_px_w,
        page_h=page_px_h,
        margin=margin_px,
        padding=args.padding_px,
        title_h=title_h
    )

    if not choice:
        print("Unable to compute a layout; try reducing margins or padding.")
        return

    orient, cols, rows, inner_w, inner_h, cell_w, cell_h = choice

    # construct canvas (portrait or landscape)
    if orient == "portrait":
        canvas_w, canvas_h = page_px_w, page_px_h
    else:
        canvas_w, canvas_h = page_px_h, page_px_w

    sheet = Image.new("RGB", (canvas_w, canvas_h), args.bg)
    draw = ImageDraw.Draw(sheet)

    # Title
    y_offset = margin_px
    if args.title.strip():
        try:
            # PIL default font is fine; if you want a TTF, add a path here.
            font = ImageFont.load_default()
            # Better visual size approximation using default bitmap font: scale via multiple draws
            draw.text((margin_px, y_offset), args.title, fill=(0,0,0), font=font)
        except Exception:
            pass
        y_offset += title_h

    # Compute top-left of inner area
    inner_left = margin_px
    inner_top = y_offset
    # recompute inner_h after using title band
    if orient == "portrait":
        inner_h = canvas_h - inner_top - margin_px
    else:
        inner_h = canvas_h - inner_top - margin_px

    # Place images row-major
    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx >= n:
                break
            _, im = images[idx]
            # Compute cell bounds
            x0 = int(inner_left + args.padding_px + c * (cell_w + args.padding_px))
            y0 = int(inner_top  + args.padding_px + r * (cell_h + args.padding_px))
            x1 = int(x0 + cell_w)
            y1 = int(y0 + cell_h)
            cell_w_px = max(1, x1 - x0)
            cell_h_px = max(1, y1 - y0)

            # Fit image into cell while preserving aspect ratio
            iw, ih = im.size
            scale = min(cell_w_px / iw, cell_h_px / ih)
            tw = max(1, int(iw * scale))
            th = max(1, int(ih * scale))
            thumb = im.resize((tw, th), Image.LANCZOS)

            # center in cell
            cx = x0 + (cell_w_px - tw) // 2
            cy = y0 + (cell_h_px - th) // 2
            sheet.paste(thumb, (cx, cy))
            idx += 1

    # Output
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    base_out = args.output if args.output else f"tear_sheet_{ts}"
    raster_path = f"{base_out}.{args.ext}"
    pdf_path = f"{base_out}.pdf"

    # Save raster
    sheet.save(raster_path, dpi=(args.dpi, args.dpi))
    # Save PDF (single page)
    sheet.save(pdf_path, "PDF", resolution=args.dpi)

    print(f"Saved: {os.path.abspath(raster_path)}")
    print(f"Saved: {os.path.abspath(pdf_path)}")

if __name__ == "__main__":
    main()
