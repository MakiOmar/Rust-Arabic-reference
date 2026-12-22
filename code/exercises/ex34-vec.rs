fn main() {
    let mut numbers = vec![3, 1, 2, 2, 5];
    numbers.sort_unstable();
    println!("sorted: {numbers:?}");

    numbers.dedup();
    println!("deduped: {numbers:?}");

    numbers.retain(|n| *n > 1);
    println!("retained: {numbers:?}");

    let sum: i32 = numbers.iter().sum();
    println!("sum: {sum}");

    let windows: Vec<&[i32]> = numbers.windows(2).collect();
    println!("windows: {windows:?}");

    let mut extended = numbers.clone();
    extended.extend([8, 9]);
    println!("extended: {extended:?}");

    println!("contains 9: {}", extended.contains(&9));
}
