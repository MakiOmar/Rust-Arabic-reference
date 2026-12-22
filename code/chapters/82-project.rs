use std::io::{self, BufRead};

fn search<'a>(query: &str, lines: &'a [String]) -> Vec<&'a str> {
    let mut found = Vec::new();
    for line in lines {
        if line.contains(query) {
            found.push(line.as_str());
        }
    }
    found
}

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

    if lines.len() < 2 {
        eprintln!("الاستخدام: السطر الأول كلمة البحث، وما بعده النص.");
        return;
    }

    let query = lines.remove(0);
    let found = search(&query, &lines);

    for (index, line) in found.iter().enumerate() {
        println!("{}: {line}", index + 1);
    }
    println!("كلمة البحث: {query}");
    println!("عدد النتائج: {}", found.len());
}
