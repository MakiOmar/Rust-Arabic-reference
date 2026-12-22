use std::ops::Deref;

struct Wrapper(String);

impl Deref for Wrapper {
    type Target = String;

    fn deref(&self) -> &String {
        &self.0
    }
}

fn shout(text: &str) {
    println!("{}!", text.to_uppercase());
}

fn main() {
    let boxed = Box::new(String::from("hello"));
    shout(&boxed);

    let wrapped = Wrapper(String::from("wrapped"));
    println!("length: {}", wrapped.len());
    shout(&wrapped);
}
