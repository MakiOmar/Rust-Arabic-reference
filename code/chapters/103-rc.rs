use std::rc::Rc;

fn main() {
    let shared = Rc::new(String::from("shared text"));
    println!("count before: {}", Rc::strong_count(&shared));

    let a = Rc::clone(&shared);
    let b = Rc::clone(&shared);
    println!("count after: {}", Rc::strong_count(&shared));

    println!("{} / {} / {}", shared, a, b);
}
