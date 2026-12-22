fn apply_twice<F>(f: F, n: i32) -> i32
where
    F: Fn(i32) -> i32,
{
    f(f(n))
}

fn make_adder(step: i32) -> Box<dyn Fn(i32) -> i32> {
    Box::new(move |n| n + step)
}

fn main() {
    let add_one = make_adder(1);
    println!("twice: {}", apply_twice(add_one, 5));

    let add_ten = make_adder(10);
    println!("ten: {}", add_ten(5));

    let mut calls = 0;
    let mut count = |n: i32| {
        calls += 1;
        n + calls
    };
    println!("first: {}", count(0));
    println!("second: {}", count(0));
}
