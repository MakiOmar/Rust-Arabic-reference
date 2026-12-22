fn main() {
    for n in [0, 1, 2, 7, 42] {
        println!("{} -> {}", n, label(n));
    }
}

fn label(n: i32) -> &'static str {
    match n {
        0 => "zero",
        1 | 2 => "small",
        3..=9 => "medium",
        _ => "large",
    }
}
