fn main() {
    let mut s = String::from("hello");

    let r1 = &s;
    let r2 = &s;
    println!("{r1} and {r2}");
    // r1 and r2 are unused after this line, so their borrows end.

    let r3 = &mut s;
    r3.push('!');
    println!("{r3}");
}
