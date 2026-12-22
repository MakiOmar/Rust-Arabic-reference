use std::io;

fn main() {
    let secret = 7;
    let mut attempts = 0;

    loop {
        println!("guess a number between 1 and 10");

        let mut input = String::new();
        io::stdin()
            .read_line(&mut input)
            .expect("could not read the line");

        let guess: u32 =
            input.trim().parse().expect("that is not a number");
        attempts += 1;

        if guess == secret {
            println!("you got it in {attempts} attempts");
            break;
        } else if guess < secret {
            println!("too low");
        } else {
            println!("too high");
        }
    }
}
