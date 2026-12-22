use std::rc::Rc;

#[derive(Debug)]
struct Config {
    name: String,
}

fn main() {
    let config = Rc::new(Config {
        name: String::from("main"),
    });
    let first = Rc::clone(&config);
    println!("before: {}", Rc::strong_count(&config));

    {
        let second = Rc::clone(&config);
        println!("inside: {}", Rc::strong_count(&config));
        println!("{} and {}", first.name, second.name);
    }

    println!("after: {}", Rc::strong_count(&config));
}
