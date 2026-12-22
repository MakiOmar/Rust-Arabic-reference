fn main() {
    let mut text = String::from("hello");
    text.push_str(" world");
    text.push('!');

    println!("{text}");
    println!("length = {}", text.len());

    let joined = format!("{text} / {}", 2026);
    println!("{joined}");

    for word in text.split_whitespace() {
        println!("word = {word}");
    }
}
