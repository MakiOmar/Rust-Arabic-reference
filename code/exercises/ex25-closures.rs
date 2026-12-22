fn make_counter(start: i32) -> impl FnMut() -> i32 {
    let mut current = start;
    move || {
        current += 1;
        current
    }
}

fn main() {
    let mut counter = make_counter(10);
    println!("{}", counter());
    println!("{}", counter());
    println!("{}", counter());
}
