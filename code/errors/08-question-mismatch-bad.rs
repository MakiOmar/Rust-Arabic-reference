use std::fs;

fn read(path: &str) -> Result<String, String> {
    let text = fs::read_to_string(path)?;
    Ok(text)
}

fn main() {
    println!("{:?}", read("missing.txt"));
}
