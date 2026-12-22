use std::thread;
use std::time::Duration;

fn main() {
    let handle = thread::spawn(|| {
        thread::sleep(Duration::from_millis(20));
        21 * 2
    });

    println!("waiting");
    let answer = handle.join().expect("thread panicked");
    println!("answer: {answer}");
}
