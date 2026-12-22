struct Counter {
    count: u32,
}

impl Counter {
    fn new() -> Self {
        Self { count: 0 }
    }

    fn bump(&mut self) {
        self.count += 1;
    }
}

fn main() {
    let mut counter = Counter::new();
    counter.increment();
    println!("{}", counter.count);
}
