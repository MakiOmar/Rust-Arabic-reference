fn first_word(text: &str) -> &str {
    let bytes = text.as_bytes();
    let mut end = bytes.len();
    let mut i = 0;

    while i < bytes.len() {
        if bytes[i] == b' ' {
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

    let arabic = String::from("سلام عليكم جميعًا");
    println!("{}", first_word(&arabic));
}
