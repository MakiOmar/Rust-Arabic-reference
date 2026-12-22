#[derive(Debug, Clone)]
struct Settings {
    theme: String,
    font_size: u8,
    autosave: bool,
}

fn main() {
    let base = Settings {
        theme: String::from("dark"),
        font_size: 14,
        autosave: true,
    };

    let bigger = Settings {
        font_size: 18,
        ..base.clone()
    };

    println!(
        "base: {} / {} / {}",
        base.theme, base.font_size, base.autosave
    );
    println!(
        "bigger: {} / {} / {}",
        bigger.theme, bigger.font_size, bigger.autosave
    );
}
