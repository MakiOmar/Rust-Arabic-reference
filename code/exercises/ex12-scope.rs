use std::thread;

fn main() {
    let data = [1, 2, 3, 4, 5, 6];

    let (first, second) = data.split_at(3);

    let total = thread::scope(|scope| {
        let left = scope.spawn(|| first.iter().sum::<i32>());
        let right = scope.spawn(|| second.iter().sum::<i32>());
        left.join().expect("left panicked")
            + right.join().expect("right panicked")
    });

    println!("first half: {first:?}");
    println!("second half: {second:?}");
    println!("total: {total}");
}
