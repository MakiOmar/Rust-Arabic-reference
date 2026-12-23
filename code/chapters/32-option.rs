fn main() {
    match first_word("hello world") {
        Some(word) => println!("first word: {word}"),
        None => println!("empty input"),
    }

    if let Some(word) = first_word("") {
        println!("{word}");
    } else {
        println!("nothing to show");
    }

    let len = match first_word("hello") {
        Some(word) => word.len(),
        None => 0,
    };
    println!("len = {len}");
}

fn first_word(text: &str) -> Option<&str> {
    text.split_whitespace().next()
}
