fn search<'a>(query: &str, lines: &'a [&'a str]) -> Vec<&'a str> {
    let mut found = Vec::new();
    for line in lines {
        if line.contains(query) {
            found.push(*line);
        }
    }
    found
}

fn main() {
    let lines = [
        "Rust تحمي الذاكرة",
        "الـ ownership قلب اللغة",
        "كل شيء يبدأ من Rust",
    ];
    let found = search("Rust", &lines);

    for line in &found {
        println!("{line}");
    }
    println!("عدد النتائج: {}", found.len());
}
