use std::sync::{Arc, Mutex};
use std::thread;

fn main() {
    let results = Arc::new(Mutex::new(Vec::new()));
    let mut handles = Vec::new();

    for n in [3, 1, 2] {
        let results = Arc::clone(&results);
        handles.push(thread::spawn(move || {
            results.lock().expect("poisoned").push(n * 10);
        }));
    }

    for handle in handles {
        handle.join().expect("thread panicked");
    }

    let mut collected = results.lock().expect("poisoned").clone();
    collected.sort_unstable();
    println!("collected: {collected:?}");
}
