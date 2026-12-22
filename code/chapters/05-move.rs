fn main() {
    let s1 = String::from("hello");
    let s2 = s1; // s1 is moved into s2

    // println!("{s1}"); // E0382: use of moved value
    println!("{s2}");
}
