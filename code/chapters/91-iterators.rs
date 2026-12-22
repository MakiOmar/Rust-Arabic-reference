fn main() {
    let numbers = [1, 2, 3, 4, 5, 6];

    let doubled: Vec<i32> = numbers.iter().map(|n| n * 2).collect();
    println!("{:?}", doubled);

    let even: Vec<&i32> =
        numbers.iter().filter(|n| **n % 2 == 0).collect();
    println!("{:?}", even);

    let total: i32 = numbers.iter().sum();
    println!("{}", total);
}
