use std::env;
use std::error::Error;
use std::fs::{self, File};
use std::io::BufWriter;
use std::path::{Path, PathBuf};

use swash::scale::{Render, ScaleContext, Source};
use swash::zeno::{Format, Vector};
use swash::FontRef;

struct Options {
    font: PathBuf,
    output: PathBuf,
    characters: String,
    size: f32,
    cell_width: usize,
    cell_height: usize,
    baseline: i32,
}

fn parse_args() -> Result<Options, Box<dyn Error>> {
    let mut args = env::args().skip(1);
    let mut font = None;
    let mut output = None;
    let mut characters = None;
    let mut size = 16.0;
    let mut cell_width = 11;
    let mut cell_height = 14;
    let mut baseline = 11;

    while let Some(argument) = args.next() {
        let value = args
            .next()
            .ok_or_else(|| format!("Missing value after {argument}"))?;
        match argument.as_str() {
            "--font" => font = Some(PathBuf::from(value)),
            "--output" => output = Some(PathBuf::from(value)),
            "--characters" => characters = Some(value),
            "--size" => size = value.parse()?,
            "--cell-width" => cell_width = value.parse()?,
            "--cell-height" => cell_height = value.parse()?,
            "--baseline" => baseline = value.parse()?,
            _ => return Err(format!("Unknown argument: {argument}").into()),
        }
    }

    Ok(Options {
        font: font.ok_or("--font is required")?,
        output: output.ok_or("--output is required")?,
        characters: characters.ok_or("--characters is required")?,
        size,
        cell_width,
        cell_height,
        baseline,
    })
}

fn save_rgba(path: &Path, width: usize, height: usize, data: &[u8]) -> Result<(), Box<dyn Error>> {
    let file = File::create(path)?;
    let mut encoder = png::Encoder::new(BufWriter::new(file), width as u32, height as u32);
    encoder.set_color(png::ColorType::Rgba);
    encoder.set_depth(png::BitDepth::Eight);
    encoder.write_header()?.write_image_data(data)?;
    Ok(())
}

fn main() -> Result<(), Box<dyn Error>> {
    let options = parse_args()?;
    fs::create_dir_all(&options.output)?;
    let data = fs::read(&options.font)?;
    let font = FontRef::from_index(&data, 0).ok_or("Unable to parse font")?;
    let mut context = ScaleContext::new();

    for character in options.characters.chars() {
        let glyph_id = font.charmap().map(character);
        let mut scaler = context
            .builder(font)
            .size(options.size)
            .hint(true)
            .build();
        let image = Render::new(&[Source::Outline])
            .format(Format::Alpha)
            .offset(Vector::new(0.0, 0.0))
            .render(&mut scaler, glyph_id)
            .ok_or_else(|| format!("Unable to render U+{:04X}", character as u32))?;

        let mut raw = vec![0u8; options.cell_width * options.cell_height * 4];
        let mut threshold = vec![0u8; raw.len()];
        for source_y in 0..image.placement.height as usize {
            for source_x in 0..image.placement.width as usize {
                let source_index = source_y * image.placement.width as usize + source_x;
                let destination_x = image.placement.left + source_x as i32;
                let destination_y = options.baseline - image.placement.top + source_y as i32;
                if destination_x < 0
                    || destination_y < 0
                    || destination_x >= options.cell_width as i32
                    || destination_y >= options.cell_height as i32
                {
                    continue;
                }
                let destination_index =
                    (destination_y as usize * options.cell_width + destination_x as usize) * 4;
                let alpha = image.data[source_index];
                raw[destination_index..destination_index + 4]
                    .copy_from_slice(&[255, 255, 255, alpha]);
                let binary_alpha = if alpha >= 128 { 255 } else { 0 };
                threshold[destination_index..destination_index + 4]
                    .copy_from_slice(&[255, 255, 255, binary_alpha]);
            }
        }

        let stem = format!("U+{:04X}", character as u32);
        save_rgba(
            &options.output.join(format!("{stem}-swash-alpha.png")),
            options.cell_width,
            options.cell_height,
            &raw,
        )?;
        save_rgba(
            &options.output.join(format!("{stem}-swash-threshold.png")),
            options.cell_width,
            options.cell_height,
            &threshold,
        )?;

        println!(
            "{} glyph={} placement=left:{} top:{} width:{} height:{} content:{:?}",
            stem,
            glyph_id,
            image.placement.left,
            image.placement.top,
            image.placement.width,
            image.placement.height,
            image.content
        );
        for y in 0..options.cell_height {
            let mut row = String::new();
            for x in 0..options.cell_width {
                let alpha = raw[(y * options.cell_width + x) * 4 + 3];
                row.push(if alpha >= 192 {
                    '#'
                } else if alpha >= 64 {
                    '+'
                } else if alpha > 0 {
                    '.'
                } else {
                    ' '
                });
            }
            println!("{row}");
        }
    }
    Ok(())
}
