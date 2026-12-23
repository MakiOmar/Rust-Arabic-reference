fn main() {
    let mut text = String::from("alpha");
    text.push_str(" beta");
    text.push('!');
    println!("text: {text}");

    println!("chars: {}", text.chars().count());
    println!("bytes: {}", text.len());
    println!("first: {:?}", text.chars().next());

    let mut parts: Vec<&str> = Vec::new();
    for part in text.split(' ') {
        parts.push(part);
    }
    println!("parts: {parts:?}");

    let upper = text.to_uppercase();
    println!("upper: {upper}");

    let number: i32 = "42".trim().parse().unwrap_or(0);
    println!("number: {}", number + 1);

    let joined = parts.join("-");
    println!("joined: {joined}");
}
