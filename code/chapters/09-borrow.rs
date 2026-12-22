fn main() {
    let s1 = String::from("hello");
    let len = calculate_length(&s1);

    println!("the length of '{s1}' is {len}");
}

// `&String` is on purpose, to show the exact type borrowed.
// clippy's advice to take `&str` is the better signature, and the
// chapter explains why: `&str` accepts `String` and literals too.
#[allow(clippy::ptr_arg)]
fn calculate_length(s: &String) -> usize {
    s.len()
}
