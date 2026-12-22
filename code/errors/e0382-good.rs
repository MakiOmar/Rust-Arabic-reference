fn main() {
    let s = String::from("hello");
    let t = s.clone(); // or: let t = &s;

    println!("{s}");
    println!("{t}");
}
