macro_rules! make_counter {
    ($name:ident) => {
        struct $name {
            count: u32,
        }

        impl $name {
            fn new() -> Self {
                Self { count: 0 }
            }

            fn bump(&mut self) {
                self.count += 1;
            }
        }
    };
}

make_counter!(Counter);

fn main() {
    let mut counter = Counter::new();
    counter.bump();
    counter.bump();
    println!("count: {}", counter.count);
}
