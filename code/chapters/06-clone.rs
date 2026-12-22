fn main() {
    let s1 = String::from("hello");
    let s2 = s1.clone(); // deep copy: both own their own heap data

    println!("s1 = {s1}, s2 = {s2}");
}
