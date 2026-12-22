fn main() {
    let numbers = [1, 2, 3];

    let loud = numbers.iter().map(|n| {
        println!("أحسب {n}");
        n * 10
    });

    println!("لم يُحسب شيء بعد");
    let taken: Vec<i32> = loud.take(2).collect();
    println!("{:?}", taken);
}
