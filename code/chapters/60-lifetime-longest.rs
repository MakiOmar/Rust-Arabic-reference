fn longest<'a>(x: &'a str, y: &'a str) -> &'a str {
    if x.len() > y.len() {
        x
    } else {
        y
    }
}

fn main() {
    let first = String::from("طويل جدًا");
    let second = "قصير";

    println!("{}", longest(&first, second));
}
