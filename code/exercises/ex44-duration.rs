use std::thread;
use std::time::{Duration, Instant};

fn main() {
    let short = Duration::from_millis(250);
    let long = Duration::from_secs(1);
    println!("sum ms: {}", (short + long).as_millis());
    println!("longer: {}", long > short);
    println!("secs part: {}", long.as_secs());
    println!("millis part: {}", long.subsec_millis());

    let start = Instant::now();
    thread::sleep(Duration::from_millis(10));
    let elapsed = start.elapsed();
    println!(
        "waited at least 10ms: {}",
        elapsed >= Duration::from_millis(10)
    );
}
