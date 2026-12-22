fn main() {
    let mut s = String::from("hello");

    {
        let r1 = &mut s;
        r1.push('!');
    }

    let r2 = &mut s;
    r2.push('?');

    println!("{r2}");
}
