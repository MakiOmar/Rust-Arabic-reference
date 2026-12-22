use std::fs;
use std::path::PathBuf;

fn main() {
    let mut path: PathBuf = std::env::temp_dir();
    path.push("rust-ar-example.txt");

    fs::write(&path, "line one\nline two\n").expect("write");
    let read = fs::read_to_string(&path).expect("read");
    println!("lines: {}", read.lines().count());
    println!("bytes: {}", fs::metadata(&path).expect("metadata").len());
    println!("contains: {}", read.contains("two"));

    fs::remove_file(&path).expect("remove");
    println!("removed: {}", !path.exists());
}
