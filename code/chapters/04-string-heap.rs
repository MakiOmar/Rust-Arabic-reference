fn main() {
    let mut s = String::from("ownership");
    println!("{s} (len = {}, capacity = {})", s.len(), s.capacity());

    s.push_str(" in rust");
    println!("{s} (len = {})", s.len());
}
