fn double(n: i32) -> i32 {
    n * 2
}

fn square(n: i32) -> i32 {
    n * n
}

fn apply(f: fn(i32) -> i32, n: i32) -> i32 {
    f(n)
}

fn main() {
    println!("double: {}", apply(double, 5));
    println!("square: {}", apply(square, 5));

    let operations: [fn(i32) -> i32; 2] = [double, square];
    for (i, operation) in operations.iter().enumerate() {
        println!("op {i}: {}", operation(3));
    }
}
