fn longest_word(text: &str) -> &str {
    let mut longest = "";

    for word in text.split_whitespace() {
        if word.len() > longest.len() {
            longest = word;
        }
    }

    longest
}

fn main() {
    let s = String::from("ownership is the hardest part");

    println!("{}", longest_word(&s));
}
