📄 img2tearsheet_letter

A Python script to automatically create a tear sheet (contact sheet / collage) from a folder of images.
It packs as many images as possible onto a single US Letter page (8.5 × 11 inches) at high resolution, automatically choosing portrait or landscape to maximize image size.

Outputs both:

PNG/JPG (for digital sharing)

PDF (for print)

🚀 Features

Auto-fits all images on one page (no manual layout needed).

Chooses portrait or landscape based on what gives larger thumbnails.

Preserves aspect ratio for each image.

Adjustable margins, padding, DPI, and background color.

Optional title/header text at the top of the page.

Windows-safe paths (forward slashes, works on PowerShell).

Supports multiple formats: .png, .jpg, .jpeg, .webp, .bmp, .tif, .tiff.

📦 Requirements

Python 3.8+

Pillow (PIL fork)

Install dependencies:

pip install pillow

⚡ Usage

From PowerShell (Windows):

cd F:\Docker\ComfyUI\ComfyUI\output

# Basic usage: fit all images in this folder
python .\img2tearsheet_letter.py --input . --output tear_sheet

🔧 Options
Option	Default	Description
--input / -i	.	Input folder containing images
--output / -o	tear_sheet_<timestamp>	Output filename (without extension)
--dpi	300	Page DPI (use 300 for print-quality, 150 for drafts)
--margin_in	0.25	Page margin in inches (applies to all sides)
--padding_px	12	Padding between thumbnails in pixels
--bg	#FFFFFF	Background color (hex code or name)
--title	(none)	Optional title/header text
--font_size	28	Font size for title
--ext	png	Raster output format: png, jpg, or jpeg
🖼️ Examples

1. Basic tear sheet (PNG + PDF):

python .\img2tearsheet_letter.py --input . --output tear_sheet


2. With a title:

python .\img2tearsheet_letter.py --input . --output tear_sheet --title "Pixar Character Variations"


3. More images per page (reduce margins/padding):

python .\img2tearsheet_letter.py --margin_in 0.2 --padding_px 6


4. JPG output instead of PNG:

python .\img2tearsheet_letter.py --ext jpg

📂 Output

tear_sheet_YYYYMMDD_HHMMSS.png (or .jpg)

tear_sheet_YYYYMMDD_HHMMSS.pdf

Both will be saved in the folder where you run the script (unless you give an explicit --output path).

📝 Notes

Script always uses US Letter (8.5 × 11 inches).

All images are scaled to fit inside their grid cell while preserving aspect ratio.

If you want multi-page support (e.g., force a minimum thumbnail size and overflow onto more pages), the script can be extended easily.
