use std::env;
use std::fs;

fn main() {
    let path = env::args()
        .nth(1)
        .unwrap_or_else(|| String::from("code/inputs/notes.txt"));

    let text = match fs::read_to_string(&path) {
        Ok(content) => content,
        Err(error) => {
            eprintln!("تعذّرت قراءة {path}: {error}");
            return;
        }
    };

    println!("عدد الأسطر: {}", text.lines().count());
    if let Some(first) = text.lines().next() {
        println!("أول سطر: {first}");
    }
}
