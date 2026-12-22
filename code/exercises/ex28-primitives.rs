fn main() {
    let big: i64 = 300;
    let small: i32 = big as i32;
    println!("cast: {small}");

    let text = "42";
    let parsed: Result<i32, _> = text.parse();
    println!("parsed: {parsed:?}");

    let bad: Result<i32, _> = "4x2".parse();
    println!("bad: {}", bad.is_err());

    let top = i32::MAX;
    println!("overflow safe: {:?}", top.checked_add(1));
    println!("wrapping: {}", top.wrapping_add(1));

    let float = 2.7_f64;
    println!("trunc: {}", float as i32);
    println!("rounded: {}", float.round());
}
