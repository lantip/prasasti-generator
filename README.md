# Prasasti Nusantara Generator

A web-based **Prasasti (stone inscription) generator** built with **FastAPI**, **Pillow**, and **HarfBuzz** for rendering Latin text into traditional **Aksara Nusantara** scripts and simulating engraved inscriptions on stone textures.

This project focuses on accurate script shaping and realistic stone engraving visualization for educational, cultural, and creative purposes.

Repository:
[https://github.com/lantip/prasasti-generator](https://github.com/lantip/prasasti-generator)

---

# 🏗 Project Architecture

This project is a **FastAPI web application** with server-side rendering using Jinja2 templates.

## 📁 Project Structure

```
├── helper
│   ├── __init__.py
│   ├── engine.py        # Core rendering logic (PrasastiMaker)
│   └── utils.py         # Utility helpers
├── LICENSE.md
├── main.py              # FastAPI application entry point
├── README.md
├── requirements.txt
├── static
│   ├── font             # Aksara font files
│   ├── logo.png
│   ├── prasasti-landing.jpg
│   ├── stone            # Stone texture images
│   └── twit.png
└── templates
    └── index.html       # Main UI template
```

---

# ⚙️ How It Works

## 1️⃣ FastAPI Backend (`main.py`)

The backend:

* Serves the web interface via Jinja2 templates
* Loads available script schemes from `FONT_MAP`
* Accepts form submission from the frontend
* Calls `PrasastiMaker` (from `helper/engine.py`)
* Streams the generated PNG image as response

Main endpoint:

```
POST /generate_prasasti
```

It receives:

* `text_input`
* `scheme_name`
* `font_size`
* `scale_factor`
* `align_mode`
* `image_file_path`
* `combine_mode`

The response is a streamed PNG image.

---

## 2️⃣ Rendering Engine (`helper/engine.py`)

`PrasastiMaker` handles:

* Latin → Aksara transcription
* HarfBuzz glyph shaping
* SVG or raster text rendering
* Text alignment (left / center / right)
* Cropping
* Scaling
* Engraving simulation
* Blending text with stone textures

The engine writes the result into a buffer and returns PNG output.

---

# ✨ Features

* Latin-to-Aksara transcription
* Multiple Nusantara scripts (based on available fonts)
* Realistic stone engraving simulation
* Adjustable font size
* Adjustable scale factor
* Text alignment control
* Multiple stone backgrounds
* Live preview via web UI
* High-resolution PNG output

---

# 🔤 Supported Scripts

Scripts are determined by available fonts inside:

```
static/font/
```

Current schemes (based on `FONT_MAP`):

* bali
* batak
* jawa
* kawi
* pegon
* rejang
* sunda

To add a new script:

1. Add font file to `static/font/`
2. Register it inside `FONT_MAP` in `main.py`

---

# 🚀 Installation

## Requirements

* Python 3.8+
* System libraries required by Cairo (for cairosvg)

## Install Dependencies

```bash
pip install -r requirements.txt
```

Or manually:

```bash
pip install fastapi uvicorn Pillow svgwrite fontTools uharfbuzz cairosvg jinja2
```

---

# ▶️ Running the Application

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Then open your browser:

```
http://127.0.0.1:8000
```

---

# 🖼 Engraving Simulation

The engraving effect is achieved by:

* Rendering shaped glyphs
* Applying depth illusion (highlight + shadow)
* Blending with stone texture
* Adjusting contrast to mimic carved surfaces

This produces a carved inscription look rather than flat typography.

---

# 🧠 Technical Notes

* Uses HarfBuzz for proper OpenType shaping
* Ensures correct diacritic placement
* Supports scaling for print-quality output
* Streams PNG directly without temporary file storage
* Uses in-memory buffer for performance

---

# 🎓 Use Cases

* Cultural education
* Historical visualization
* Museum installations
* Script preservation initiatives
* Typography experimentation
* Print and merchandise production

---

# 📜 License

Released under the **ABRMS License**.

You are free to:

* Use commercially
* Modify
* Redistribute

No warranty is provided.

We encourage users who benefit financially from this project to share part of their profit for education or social causes.

> Ilmu yang bermanfaat adalah ilmu yang dibagikan.

---

# ❤️ Support the Mission

If this project supports your work:

* Share it
* Contribute improvements
* Help preserve Nusantara scripts
* Support educational initiatives

Together we keep the spirit of Nusantara alive.
