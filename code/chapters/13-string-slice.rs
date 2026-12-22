fn main() {
    let s = String::from("  rust in arabic  ");
    let trimmed = s.trim();

    println!("[{trimmed}]");
    println!("first four bytes: {}", &trimmed[..4]);
    println!("ascii only: {}", trimmed.is_ascii());
}
