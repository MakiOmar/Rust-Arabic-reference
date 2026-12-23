fn main() {
    let big: i64 = 300;
    let small = big as i32;
    println!("300 as i32 = {small}");

    println!("i32::MAX = {}", i32::MAX);
    println!("wrapping_add = {}", i32::MAX.wrapping_add(1));
    println!("checked_add works = {}", i32::MAX.checked_add(1).is_some());

    let f = 2.7_f64;
    println!("2.7 as i32 = {}", f as i32);
    println!("2.7 rounded = {}", f.round() as i32);
}
