fn main() {
    let numbers = [10, 20, 30, 40, 50];

    println!("middle = {}", sum(&numbers[1..4]));
    println!("whole  = {}", sum(&numbers));
}

fn sum(values: &[i32]) -> i32 {
    values.iter().sum()
}
