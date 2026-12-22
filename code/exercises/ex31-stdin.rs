use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut total = 0;
    let mut lines = 0;

    for line in stdin.lock().lines() {
        let line = line.expect("read failed");
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        match trimmed.parse::<i32>() {
            Ok(number) => total += number,
            Err(_) => println!("skipped: {trimmed}"),
        }
        lines += 1;
    }

    println!("lines: {lines}");
    println!("total: {total}");
}
