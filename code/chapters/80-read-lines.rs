use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines: Vec<String> = Vec::new();

    for line in stdin.lock().lines() {
        match line {
            Ok(text) => lines.push(text),
            Err(error) => {
                eprintln!("تعذّرت القراءة: {error}");
                return;
            }
        }
    }

    println!("عدد الأسطر: {}", lines.len());
}
