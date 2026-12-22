use std::thread;

fn main() {
    let numbers = vec![1, 2, 3, 4];

    let total = thread::scope(|scope| {
        let handle = scope.spawn(|| numbers.iter().sum::<i32>());
        handle.join().expect("thread panicked")
    });

    println!("total: {total}");
    println!("numbers still here: {numbers:?}");
}
