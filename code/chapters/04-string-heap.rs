fn main() {
    let mut s = String::from("ownership");
    println!("start: len = {}, capacity = {}", s.len(), s.capacity());

    s.push_str(" in rust");
    println!(
        "after push: len = {}, capacity = {}",
        s.len(),
        s.capacity()
    );
}
