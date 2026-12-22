fn main() {
    let sum = add(2, 3);
    println!("sum = {sum}");

    let doubled = double(sum);
    println!("doubled = {doubled}");

    greet("Omar");
}

fn add(a: i32, b: i32) -> i32 {
    a + b
}

fn double(n: i32) -> i32 {
    n * 2
}

fn greet(name: &str) {
    println!("hello {name}");
}
