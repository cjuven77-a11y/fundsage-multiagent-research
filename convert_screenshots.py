#!/usr/bin/env python3
"""Convert SVG screenshots to PNG with Chinese font support."""
import os
import re
from pathlib import Path

def fix_svg_fonts(svg_path):
    """Add Chinese font fallback to SVG."""
    with open(svg_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace font-family to include Chinese fonts
    # Add Microsoft YaHei (Windows) and Noto Sans CJK (Linux) as fallbacks
    content = re.sub(
        r'font-family:\s*Fira Code,\s*monospace;',
        'font-family: "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Fira Code", monospace;',
        content
    )
    
    # Also fix the title font
    content = re.sub(
        r'font-family:\s*arial;',
        'font-family: "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", arial, sans-serif;',
        content
    )
    
    return content

def convert_svg_to_png(svg_path, png_path, width=1200):
    """Convert SVG to PNG using cairosvg."""
    try:
        import cairosvg
        # Fix fonts first
        fixed_svg = fix_svg_fonts(svg_path)
        
        # Write fixed SVG to temp file
        temp_svg = svg_path + '.fixed'
        with open(temp_svg, 'w', encoding='utf-8') as f:
            f.write(fixed_svg)
        
        # Convert to PNG
        cairosvg.svg2png(url=temp_svg, write_to=png_path, output_width=width)
        
        # Clean up temp file
        os.remove(temp_svg)
        
        return True
    except Exception as e:
        print(f"Error converting {svg_path}: {e}")
        return False

def main():
    cli_dir = Path("E:/Agent项目/8.多智能体LLM金融交易_项目源码/TradingAgents/assets/cli")
    
    svg_files = [
        "cli_init.png.svg",
        "cli_news.png.svg",
        "cli_technical.png.svg",
        "cli_transaction.png.svg",
    ]
    
    for svg_file in svg_files:
        svg_path = cli_dir / svg_file
        png_path = cli_dir / svg_file.replace('.png.svg', '.png')
        
        print(f"Converting {svg_file} -> {png_path.name}...")
        if convert_svg_to_png(svg_path, png_path, width=1200):
            size = png_path.stat().st_size / 1024
            print(f"  ✓ Success ({size:.1f} KB)")
        else:
            print(f"  ✗ Failed")

if __name__ == "__main__":
    main()
