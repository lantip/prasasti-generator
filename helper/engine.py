from typing import Dict, List, Tuple
from PIL import Image, ImageFilter, ImageChops, ImageDraw, ImageFont, ImageStat
import svgwrite
import os
import io
from fontTools.ttLib import TTFont 
from fontTools.pens.svgPathPen import SVGPathPen as SVGPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform
import xml.etree.ElementTree as ET
from pathlib import Path
import uharfbuzz as hb
from .utils import ScriptConverter

class PrasastiMaker:
    def __init__(
        self,
        alpha_threshold=10,
        border_size=10,
        border_color=(255, 255, 255, 255),
        shadow_size=0,
        shadow_color=(0, 0, 0),
        shadow_transparency=100,
        shadow_blur_strength=6,
        padding=20,
        bg_color=(255, 255, 255, 255),
        bg_transparent=True,
        crop=True,
        font_path: str = None, 
        font_size: int = 100,  
        text_color: tuple = (0, 0, 0, 255),
        text_align: str = "center"
    ):
        self.alpha_threshold = alpha_threshold
        self.border_size = border_size
        self.border_color = border_color
        self.shadow_size = shadow_size
        self.shadow_color = shadow_color
        self.shadow_transparency = shadow_transparency
        self.shadow_blur_strength = shadow_blur_strength
        self.padding = padding
        self.bg_color = bg_color
        self.bg_transparent = bg_transparent
        self.crop = crop
        self.text_align = text_align
        
        self.font_path = font_path
        self.font_size = font_size
        self.text_color = text_color
        
        if self.font_path:
            try:
                self.font = ImageFont.truetype(self.font_path, self.font_size)
                self.ttfont = TTFont(self.font_path)
                with open(self.font_path, 'rb') as f:
                    self.hb_font_data = f.read()
                self.hb_font = hb.Font(hb.Face(self.hb_font_data))
            except IOError:
                self.font = ImageFont.load_default()
                self.ttfont = None
                self.hb_font = None
        else:
            self.font = ImageFont.load_default()
            self.ttfont = None
            self.hb_font = None

        self._kawi_font_mode = self._detect_font_kawi_mode()

    def _detect_font_kawi_mode(self) -> str:
        if not self.ttfont:
            return 'unicode'
        
        cmap = self.ttfont.getBestCmap()
        if not cmap:
            return 'unicode'
        
        kawi_block = range(0x11900, 0x11950)
        kawi_covered = sum(1 for cp in kawi_block if cp in cmap)
        if kawi_covered > 0:
            return 'unicode'
        
        java_block = range(0xA980, 0xA9DF)
        java_covered = sum(1 for cp in java_block if cp in cmap)
        
        ot_scripts = []
        if 'GSUB' in self.ttfont:
            try:
                for rec in self.ttfont['GSUB'].table.ScriptList.ScriptRecord:
                    ot_scripts.append(rec.ScriptTag.strip().lower())
            except Exception:
                pass
        
        if java_covered > 10 and ('java' in ot_scripts or 'bali' in ot_scripts):
            return 'java_pua'
        
        return 'passthrough'

    def _convert_text(self, text: str, scheme_name: str) -> str:
        mode = self._kawi_font_mode if scheme_name == 'kawi' else 'unicode'
        return ScriptConverter.convert_to_script_for_font(text, scheme_name, mode)

    def _to_hex_color(self, rgba):
        return f"#{rgba[0]:02x}{rgba[1]:02x}{rgba[2]:02x}"

    def crop_transparent(self, image: Image.Image) -> Image.Image:
        if image.mode != "RGBA":
            raise ValueError("Image must be in RGBA mode for transparency detection.")
            
        bbox = image.getbbox()

        if bbox:
            left, upper, right, lower = bbox
            left = max(0, left - self.padding)
            upper = max(0, upper - self.padding)
            right = min(image.width, right + self.padding)
            lower = min(image.height, lower + self.padding)
            return image.crop((int(left), int(upper), int(right), int(lower)))
        else:
            return image

    def _render_text_as_svg_paths(self, script_text: str, font_size_units: int) -> str:
        if not self.ttfont or not self.hb_font:
            return ""

        upem = self.ttfont['head'].unitsPerEm
        gs = self.ttfont.getGlyphSet()
        
        try:
            ascender = self.ttfont['hhea'].ascender
            descender = self.ttfont['hhea'].descender
            line_gap = self.ttfont['hhea'].lineGap
        except:
            ascender = upem * 0.8
            descender = -upem * 0.2
            line_gap = upem * 0.1
            
        scale = font_size_units / upem
        line_height_upem = ascender - descender + line_gap
        
        lines = script_text.splitlines()
        
        line_data = []
        max_width_upem = 0
        
        for line in lines:
            line = line.strip('\r')
            buf = hb.Buffer()
            buf.add_str(line)
            buf.guess_segment_properties()
            hb.shape(self.hb_font, buf, {})
            
            infos = buf.glyph_infos
            positions = buf.glyph_positions
            
            current_line_width = sum(pos.x_advance for pos in positions)
            max_width_upem = max(max_width_upem, current_line_width)
            line_data.append((infos, positions, current_line_width))

        fill_pen = SVGPen(gs)
        border_pen = SVGPen(gs)
        
        glyph_order = self.ttfont.getGlyphOrder()

        for i, (infos, positions, line_width) in enumerate(line_data):
            if self.text_align == "center":
                x_offset_start = (max_width_upem - line_width) / 2
            elif self.text_align == "right":
                x_offset_start = max_width_upem - line_width
            else:
                x_offset_start = 0
                
            current_x = x_offset_start
            current_y = -(i * line_height_upem)
            
            for info, pos in zip(infos, positions):
                if info.codepoint == 0:
                    current_x += pos.x_advance
                    continue

                if info.codepoint < len(glyph_order):
                    glyph_name = glyph_order[info.codepoint]
                else:
                    glyph_name = self.ttfont.getGlyphName(info.codepoint)

                if glyph_name == '.notdef':
                    current_x += pos.x_advance
                    continue
                
                try:
                    glyph = gs[glyph_name]
                    tx = current_x + pos.x_offset
                    ty = current_y + pos.y_offset
                    
                    tp_fill = TransformPen(fill_pen, Transform().translate(tx, ty))
                    glyph.draw(tp_fill)
                    
                    tp_border = TransformPen(border_pen, Transform().translate(tx, ty))
                    glyph.draw(tp_border)
                except:
                    pass
                
                current_x += pos.x_advance

        svg_visual_padding = self.padding + self.border_size
        total_height_upem = (len(lines) * line_height_upem) - line_gap
        
        final_svg_width = (max_width_upem * scale) + (svg_visual_padding * 2)
        final_svg_height = (total_height_upem * scale) + (svg_visual_padding * 2)
        
        dwg = svgwrite.Drawing(size=(f'{final_svg_width}px', f'{final_svg_height}px'), debug=True)
        
        x_trans = svg_visual_padding
        y_trans = svg_visual_padding + (ascender * scale)
        
        final_transform = Transform(scale, 0, 0, -scale, x_trans, y_trans)
        a, b, c, d, e, f = final_transform
        transform_string = f"matrix({a:.6f},{b:.6f},{c:.6f},{d:.6f},{e:.6f},{f:.6f})"
        
        bordersize = max(23, self.border_size)

        border_commands = border_pen.getCommands()
        if border_commands and border_commands.strip():
            dwg.add(dwg.path(
                d=border_commands,
                fill='none',
                stroke=self._to_hex_color((192, 192, 192, 255)),
                stroke_width=bordersize,
                stroke_linejoin='round',
                stroke_linecap='round',
                transform=transform_string
            ))

        fill_commands = fill_pen.getCommands()
        if fill_commands and fill_commands.strip():
            dwg.add(dwg.path(
                d=fill_commands,
                fill=self._to_hex_color(self.text_color),
                transform=transform_string
            ))

        return dwg.tostring()

    def render_text_to_svg(self, text: str, scheme_name: str) -> str:
        script_text = self._convert_text(text, scheme_name)
        return self._render_text_as_svg_paths(script_text, 200)

    def _make_prasasti_from_img(self, img: Image.Image, scale_factor: float = 1.0) -> Image.Image:
        if img.mode != "RGBA":
             img = img.convert("RGBA")

        if self.crop:
            img = self.crop_transparent(img)
        
        scaled_border_size = int(self.border_size * scale_factor)
        scaled_shadow_blur = int(self.shadow_blur_strength * scale_factor)

        alpha = img.getchannel("A")
        mask = alpha.point(lambda p: 255 if p > self.alpha_threshold else 0)

        dilated = mask.filter(ImageFilter.MaxFilter(scaled_border_size * 2 + 1))
        border_mask = ImageChops.subtract(dilated, mask)
        border_mask = border_mask.filter(ImageFilter.GaussianBlur(radius=1.5)) 

        white_border_layer = Image.new("RGBA", img.size, self.border_color) 
        white_border_layer.putalpha(border_mask)
        
        shadow_layer = Image.new("RGBA", img.size, (*self.shadow_color, int(255 * (self.shadow_transparency/100))))
        shadow_mask = dilated.filter(ImageFilter.GaussianBlur(radius=scaled_shadow_blur))
        shadow_layer.putalpha(shadow_mask)

        final = Image.new("RGBA", img.size, (0, 0, 0, 0))
        final = Image.alpha_composite(final, shadow_layer)
        final = Image.alpha_composite(final, white_border_layer)
        final = Image.alpha_composite(final, img)

        return final

    def make_image_prasasti(self, image_path: Path, scale_factor: float = 1.0) -> Image.Image:
        img = Image.open(image_path).convert("RGBA")
        if scale_factor != 1.0:
            new_width = int(img.width * scale_factor)
            new_height = int(img.height * scale_factor)
            img = img.resize((new_width, new_height), Image.LANCZOS)
        return self._make_prasasti_from_img(img, scale_factor=1.0)

    def make_prasasti_from_image(self, img: Image.Image, scale_factor: float = 1.0) -> Image.Image:
        final = self._make_prasasti_from_img(img, scale_factor)
        if not self.bg_transparent:
            solid_bg = Image.new("RGBA", final.size, self.bg_color)
            solid_bg.paste(final, (0, 0), final)
            return solid_bg
        return final

    def render_text_to_image(self, text: str, scheme_name: str, scale_factor: float = 1.0) -> Image.Image:
        script_text = self._convert_text(text, scheme_name)

        if self.ttfont and self.hb_font:
            return self._render_shaped_to_image(script_text, scale_factor)

        clean_text = "\n".join(line for line in script_text.splitlines() if line.strip())
        scaled_font_size = int(self.font_size * scale_factor)
        font = ImageFont.truetype(self.font_path, scaled_font_size) if self.font_path else ImageFont.load_default()
        temp_draw = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        bbox = temp_draw.multiline_textbbox((0, 0), clean_text, font=font, align=self.text_align)
        text_width = int(bbox[2] - bbox[0])
        text_height = int(bbox[3] - bbox[1])
        buffer_padding = int((self.border_size + self.shadow_blur_strength + self.padding) * scale_factor)
        canvas_width = text_width + (buffer_padding * 2)
        canvas_height = text_height + (buffer_padding * 2)
        img = Image.new("RGBA", (int(canvas_width), int(canvas_height)), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.multiline_text((int(buffer_padding - bbox[0]), int(buffer_padding - bbox[1])), clean_text, font=font, fill=self.text_color, align=self.text_align)
        return img

    def _render_shaped_to_image(self, script_text: str, scale_factor: float = 1.0) -> Image.Image:
        upem = self.ttfont['head'].unitsPerEm
        gs = self.ttfont.getGlyphSet()

        try:
            ascender = self.ttfont['hhea'].ascender
            descender = self.ttfont['hhea'].descender
            line_gap = self.ttfont['hhea'].lineGap
        except:
            ascender = upem * 0.8
            descender = -upem * 0.2
            line_gap = upem * 0.1

        scaled_font_size = int(self.font_size * scale_factor)
        scale = scaled_font_size / upem
        line_height_upem = ascender - descender + line_gap

        lines = [line for line in script_text.splitlines() if line.strip()]

        line_data = []
        max_width_upem = 0
        for line in lines:
            buf = hb.Buffer()
            buf.add_str(line)
            buf.guess_segment_properties()
            hb.shape(self.hb_font, buf, {})
            infos = buf.glyph_infos
            positions = buf.glyph_positions
            line_width = sum(pos.x_advance for pos in positions)
            max_width_upem = max(max_width_upem, line_width)
            line_data.append((infos, positions, line_width))

        buffer_padding = int((self.border_size + self.shadow_blur_strength + self.padding) * scale_factor)
        total_height_upem = (len(lines) * line_height_upem) - line_gap
        canvas_width = int(max_width_upem * scale) + buffer_padding * 2
        canvas_height = int(total_height_upem * scale) + buffer_padding * 2

        svg_content = self._render_shaped_to_svg(script_text, scaled_font_size, buffer_padding)
        import cairosvg
        png_data = cairosvg.svg2png(bytestring=svg_content.encode('utf-8'))
        return Image.open(io.BytesIO(png_data)).convert("RGBA")

    def _render_shaped_to_svg(self, script_text: str, font_size_px: int, padding: int) -> str:
        upem = self.ttfont['head'].unitsPerEm
        gs = self.ttfont.getGlyphSet()

        try:
            ascender = self.ttfont['hhea'].ascender
            descender = self.ttfont['hhea'].descender
            line_gap = self.ttfont['hhea'].lineGap
        except:
            ascender = upem * 0.8
            descender = -upem * 0.2
            line_gap = upem * 0.1

        scale = font_size_px / upem
        line_height_upem = ascender - descender + line_gap

        lines = [line for line in script_text.splitlines() if line.strip()]
        line_data = []
        max_width_upem = 0
        for line in lines:
            buf = hb.Buffer()
            buf.add_str(line)
            buf.guess_segment_properties()
            hb.shape(self.hb_font, buf, {})
            infos = buf.glyph_infos
            positions = buf.glyph_positions
            line_width = sum(pos.x_advance for pos in positions)
            max_width_upem = max(max_width_upem, line_width)
            line_data.append((infos, positions, line_width))

        total_height_upem = (len(lines) * line_height_upem) - line_gap
        svg_w = max_width_upem * scale + padding * 2
        svg_h = total_height_upem * scale + padding * 2

        fill_pen = SVGPen(gs)
        glyph_order = self.ttfont.getGlyphOrder()

        for i, (infos, positions, line_width) in enumerate(line_data):
            if self.text_align == "center":
                x_offset_start = (max_width_upem - line_width) / 2
            elif self.text_align == "right":
                x_offset_start = max_width_upem - line_width
            else:
                x_offset_start = 0

            current_x = x_offset_start
            current_y = -(i * line_height_upem)

            for info, pos in zip(infos, positions):
                if info.codepoint == 0:
                    current_x += pos.x_advance
                    continue

                if info.codepoint < len(glyph_order):
                    glyph_name = glyph_order[info.codepoint]
                else:
                    glyph_name = self.ttfont.getGlyphName(info.codepoint)

                if glyph_name == '.notdef':
                    current_x += pos.x_advance
                    continue

                try:
                    glyph = gs[glyph_name]
                    tx = current_x + pos.x_offset
                    ty = current_y + pos.y_offset
                    tp = TransformPen(fill_pen, Transform().translate(tx, ty))
                    glyph.draw(tp)
                except Exception:
                    pass
                current_x += pos.x_advance

        x_trans = padding
        y_trans = padding + ascender * scale
        final_transform = Transform(scale, 0, 0, -scale, x_trans, y_trans)
        a, b, c, d, e, f = final_transform
        transform_str = f"matrix({a:.6f},{b:.6f},{c:.6f},{d:.6f},{e:.6f},{f:.6f})"

        dwg = svgwrite.Drawing(size=(f'{svg_w}px', f'{svg_h}px'))

        fill_commands = fill_pen.getCommands()
        if fill_commands and fill_commands.strip():
            dwg.add(dwg.path(
                d=fill_commands,
                fill=self._to_hex_color(self.text_color),
                transform=transform_str
            ))

        return dwg.tostring()

    def render_text_prasasti(self, text: str, scheme_name: str, scale_factor: float = 1.0) -> Image.Image:
        try:
            import cairosvg 
            svg_content = self.render_text_to_svg(text, scheme_name)
            png_data = cairosvg.svg2png(bytestring=svg_content.encode('utf-8'))
            text_img = Image.open(io.BytesIO(png_data)).convert("RGBA")
        except:
            text_img = self.render_text_to_image(text, scheme_name, scale_factor=1.0)

        if scale_factor != 1.0:
            text_img = text_img.resize((int(text_img.width * scale_factor), int(text_img.height * scale_factor)), Image.LANCZOS)
        return self._make_prasasti_from_img(text_img, scale_factor=scale_factor)

    def _get_stone_tones(self, stone_img: Image.Image):
        stat = ImageStat.Stat(stone_img.convert("L"))
        min_v, max_v = stat.extrema[0]
        mean_v = stat.mean[0]
        
        is_dark_stone = mean_v < 100
        
        dark_v = int(min_v * 0.5)
        dark_tone = (dark_v, dark_v, dark_v, 255)
        
        if is_dark_stone:
            light_v = int(min(255, mean_v + 80))
            light_alpha = 230
        else:
            light_v = int(min(255, max_v * 1.1))
            light_alpha = 180
            
        light_tone = (light_v, light_v, light_v, light_alpha)
        
        return dark_tone, light_tone

    def _apply_prasasti_effect(self, stone_img: Image.Image, text_mask: Image.Image) -> Image.Image:
        stone_img = stone_img.convert("RGBA")
        mask_base = text_mask.convert("L")
        
        dark_tone, light_tone = self._get_stone_tones(stone_img)
        
        depth = max(4, int(self.font_size // 10))
        blur = max(1, depth // 4)
        bevel_offset = max(1, depth // 5)

        shadow_mask = ImageChops.offset(mask_base, depth, depth)
        highlight_mask = ImageChops.offset(mask_base, -depth, -depth)
        
        inner_shadow = ImageChops.subtract(mask_base, shadow_mask).filter(ImageFilter.GaussianBlur(radius=blur))
        outer_highlight = ImageChops.subtract(mask_base, highlight_mask).filter(ImageFilter.GaussianBlur(radius=blur))
        
        bevel_mask = ImageChops.offset(mask_base, -bevel_offset, -bevel_offset)
        rim_light = ImageChops.subtract(mask_base, bevel_mask).filter(ImageFilter.BoxBlur(1))

        canvas = stone_img.copy()

        occlusion_layer = Image.new("RGBA", stone_img.size, (0, 0, 0, 220))
        canvas = Image.alpha_composite(canvas, Image.composite(occlusion_layer, Image.new("RGBA", stone_img.size), mask_base))

        floor_layer = Image.new("RGBA", stone_img.size, dark_tone)
        canvas = Image.alpha_composite(canvas, Image.composite(floor_layer, Image.new("RGBA", stone_img.size), mask_base))

        shadow_layer = Image.new("RGBA", stone_img.size, (0, 0, 0, 255))
        canvas = Image.alpha_composite(canvas, Image.composite(shadow_layer, Image.new("RGBA", stone_img.size), inner_shadow))

        highlight_layer = Image.new("RGBA", stone_img.size, light_tone)
        canvas = Image.alpha_composite(canvas, Image.composite(highlight_layer, Image.new("RGBA", stone_img.size), outer_highlight))
        
        rim_layer = Image.new("RGBA", stone_img.size, (255, 255, 255, 150))
        canvas = Image.alpha_composite(canvas, Image.composite(rim_layer, Image.new("RGBA", stone_img.size), rim_light))

        grain_overlay = stone_img.filter(ImageFilter.UnsharpMask(radius=6, percent=350))
        grain_mask = Image.eval(mask_base, lambda x: x // 4)
        canvas.paste(grain_overlay, (0, 0), grain_mask)

        return canvas

    def process_prasasti(self, image_path: Path, input_text: str, scheme_name: str, mode: str, scale: float, output_path: io.BytesIO):
        img = Image.open(image_path).convert("RGBA")
        
        target_w = 2400
        target_h = int(img.height * (target_w / img.width))
        img = img.resize((target_w, target_h), Image.LANCZOS)

        text_img_raw = self.render_text_to_image(input_text, scheme_name, scale_factor=scale)
        
        padding_pct = 0.85
        if text_img_raw.width > (img.width * padding_pct):
            new_w = int(img.width * padding_pct)
            new_h = int(text_img_raw.height * (new_w / text_img_raw.width))
            text_img_raw = text_img_raw.resize((new_w, new_h), Image.LANCZOS)
        
        full_text_mask = Image.new("L", img.size, 0)
        text_x = (img.width - text_img_raw.width) // 2
        text_y = (img.height - text_img_raw.height) // 2
        
        full_text_mask.paste(text_img_raw.getchannel("A"), (text_x, text_y))
        
        combined_base = self._apply_prasasti_effect(img, full_text_mask)
        
        if self.crop:
            bbox = combined_base.getbbox()
            if bbox:
                combined_base = combined_base.crop(bbox)

        combined_base.save(output_path, format="PNG", optimize=True)

    def process_request(self, input_text: str, scheme_name: str, output_type: str):
        scale = 4.0 if output_type == 'png_high' else 1.0
        if output_type in ('png_small', 'png_high'):
            text_image = self.render_text_to_image(input_text, scheme_name, scale_factor=scale)
            final_img = self.make_prasasti_from_image(text_image, scale_factor=scale)
            buffer = io.BytesIO()
            final_img.save(buffer, format="PNG")
            return buffer.getvalue(), 'image/png'
        elif output_type == 'svg':
            return self.render_text_to_svg(input_text, scheme_name).encode('utf-8'), 'image/svg+xml'
        return None, None