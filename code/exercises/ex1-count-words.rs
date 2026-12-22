fn count_words(text: &str) -> usize {
    text.split_whitespace().count()
}

fn main() {
    let line = String::from("ownership is a set of rules");

    println!("{}", count_words(&line));
    println!("{}", count_words(""));
}
