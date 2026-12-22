use std::sync::mpsc;
use std::thread;

fn main() {
    let (tx, rx) = mpsc::channel();
    let sender = thread::spawn(move || {
        for n in 1..=3 {
            tx.send(n).expect("receiver dropped");
        }
    });

    sender.join().expect("sender panicked");

    let mut total = 0;
    for value in rx {
        total += value;
    }
    println!("total: {total}");
}
