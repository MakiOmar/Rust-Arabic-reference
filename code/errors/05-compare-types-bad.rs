use std::io;

fn main() {
    let secret: i32 = 7;

    let mut input = String::new();
    io::stdin().read_line(&mut input).expect("no input");
    let guess: u32 = input.trim().parse().expect("not a number");

    if guess == secret {
        println!("correct");
    }
}
