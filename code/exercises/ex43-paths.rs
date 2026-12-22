use std::path::{Path, PathBuf};

fn main() {
    let mut path = PathBuf::from("/tmp");
    path.push("reports");
    path.push("march.txt");
    println!("path: {}", path.display());

    println!("file name: {:?}", path.file_name());
    println!("stem: {:?}", path.file_stem());
    println!("extension: {:?}", path.extension());
    println!("parent: {:?}", path.parent());

    let joined = Path::new("/tmp").join("a").join("b.txt");
    println!("joined: {}", joined.display());
    println!("absolute: {}", joined.is_absolute());
    println!("ends with: {}", joined.ends_with("b.txt"));
}
