fn first_word(text: &str) -> &str {
    let mut end = text.len();
    let mut i = 0;

    while i < text.len() {
        if &text[i..i + 1] == " " {
            end = i;
            break;
        }
        i += 1;
    }

    &text[..end]
}

fn main() {
    let s = String::from("ownership is the hardest part");

    println!("{}", first_word(&s));
}
