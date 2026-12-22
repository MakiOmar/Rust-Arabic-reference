fn main() {
    let number = 7;

    if number % 2 == 0 {
        println!("even");
    } else {
        println!("odd");
    }

    let label = if number > 5 { "big" } else { "small" };
    println!("label = {label}");
}
