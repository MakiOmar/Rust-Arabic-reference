fn main() {
    let add = |a: i32, b: i32| a + b;
    println!("{}", add(2, 3));

    let limit = 10;
    let above_limit = |value: i32| value > limit;
    println!("{}", above_limit(12));

    let mut count = 0;
    let mut bump = || {
        count += 1;
        count
    };
    println!("{}", bump());
    println!("{}", bump());
}
