fn main() {
    let s = String::from("hello");
    let t = s.clone();
    let r = &s;

    println!("{r} {t}");
}
