struct Noisy(&'static str);

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("dropping {}", self.0);
    }
}

fn main() {
    let first = Noisy("first");
    let second = Noisy("second");

    println!("end of main: {} {}", first.0, second.0);
}
