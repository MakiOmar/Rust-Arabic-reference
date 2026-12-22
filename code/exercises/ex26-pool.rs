use std::sync::mpsc;
use std::thread;

fn main() {
    let (sender, receiver) = mpsc::channel::<i32>();
    let receiver = std::sync::Arc::new(std::sync::Mutex::new(receiver));

    let mut handles = Vec::new();
    for _ in 0..2 {
        let receiver = std::sync::Arc::clone(&receiver);
        handles.push(thread::spawn(move || {
            let mut total = 0;
            while let Ok(n) = receiver.lock().expect("poisoned").recv()
            {
                total += n;
            }
            total
        }));
    }

    for n in [1, 2, 3, 4] {
        sender.send(n).expect("worker gone");
    }
    drop(sender);

    let total: i32 = handles
        .into_iter()
        .map(|h| h.join().expect("worker panicked"))
        .sum();
    println!("total: {total}");
}
