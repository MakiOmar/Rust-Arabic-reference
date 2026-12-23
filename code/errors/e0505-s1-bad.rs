fn main() {
    let s1 = String::from("hello");
    let r = &s1;
    let s2 = s1;

    println!("{r} {s2}");
}
