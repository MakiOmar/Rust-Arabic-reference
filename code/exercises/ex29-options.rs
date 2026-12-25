fn first_word(text: &str) -> Option<&str> {
    text.split_whitespace().next()
}

fn length_of_first(text: &str) -> Result<usize, String> {
    match first_word(text) {
        Some(word) => Ok(word.len()),
        None => Err(String::from("no word")),
    }
}

fn main() {
    let sentence = "alpha beta";
    println!("{:?}", first_word(sentence));
    println!("{:?}", length_of_first(sentence));

    let empty = "   ";
    println!("{:?}", first_word(empty));
    println!("{:?}", length_of_first(empty));
}
