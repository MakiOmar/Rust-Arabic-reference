fn describe(n: i32) -> String {
    match n {
        0 => String::from("zero"),
        small @ 1..=9 => format!("single digit: {small}"),
        large @ 10..=99 => format!("two digits: {large}"),
        other => format!("big: {other}"),
    }
}

fn main() {
    for n in [0, 7, 42, 1000] {
        println!("{}", describe(n));
    }
}
