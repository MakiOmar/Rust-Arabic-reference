fn main() {
    let mut numbers = vec![10, 20, 30];
    numbers.push(40);

    println!("all = {numbers:?}");
    println!("first = {}", numbers[0]);

    for n in &numbers {
        println!("n = {n}");
    }

    match numbers.get(2) {
        Some(value) => println!("third = {value}"),
        None => println!("no third item"),
    }

    match numbers.get(9) {
        Some(value) => println!("ninth = {value}"),
        None => println!("no ninth item"),
    }
}
