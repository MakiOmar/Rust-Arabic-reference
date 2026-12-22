fn first_word(text: &str) -> &str {
    match text.find(' ') {
        Some(index) => &text[..index],
        None => text,
    }
}

struct Holder {
    text: String,
}

impl Holder {
    fn word(&self) -> &str {
        self.text.as_str()
    }
}

fn longest<'a>(left: &'a str, right: &'a str) -> &'a str {
    if left.len() >= right.len() {
        left
    } else {
        right
    }
}

fn main() {
    let sentence = String::from("alpha beta");
    println!("first: {}", first_word(&sentence));

    let holder = Holder {
        text: String::from("held"),
    };
    println!("word: {}", holder.word());

    let a = String::from("longer");
    let b = String::from("short");
    println!("longest: {}", longest(&a, &b));
}
