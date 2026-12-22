fn main() {
    let s = String::from("hello world");
    let word = first_word(&s);

    println!("the first word is: {word}");
    // s.clear(); // E0502 while `word` is still in use
}

fn first_word(s: &str) -> &str {
    let bytes = s.as_bytes();

    for (i, &item) in bytes.iter().enumerate() {
        if item == b' ' {
            return &s[..i];
        }
    }

    s
}
