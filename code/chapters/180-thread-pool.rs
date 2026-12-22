use std::sync::mpsc;
use std::sync::{Arc, Mutex};
use std::thread;

type Job = Box<dyn FnOnce() + Send + 'static>;

struct Pool {
    sender: Option<mpsc::Sender<Job>>,
    handles: Vec<thread::JoinHandle<()>>,
}

impl Pool {
    fn new(size: usize) -> Self {
        let (sender, receiver) = mpsc::channel::<Job>();
        let receiver = Arc::new(Mutex::new(receiver));
        let mut handles = Vec::new();

        for _ in 0..size {
            let receiver = Arc::clone(&receiver);
            handles.push(thread::spawn(move || {
                while let Ok(job) =
                    receiver.lock().expect("poisoned").recv()
                {
                    job();
                }
            }));
        }

        Self {
            sender: Some(sender),
            handles,
        }
    }

    fn run(&self, job: Job) {
        if let Some(sender) = &self.sender {
            sender.send(job).expect("pool is gone");
        }
    }
}

impl Drop for Pool {
    fn drop(&mut self) {
        drop(self.sender.take());
        for handle in self.handles.drain(..) {
            handle.join().expect("worker panicked");
        }
    }
}

fn main() {
    let results = Arc::new(Mutex::new(Vec::new()));
    let pool = Pool::new(2);

    for n in [3, 1, 2] {
        let results = Arc::clone(&results);
        pool.run(Box::new(move || {
            results.lock().expect("poisoned").push(n * n);
        }));
    }

    drop(pool);

    let mut values = results.lock().expect("poisoned").clone();
    values.sort_unstable();
    println!("squares: {values:?}");
}
