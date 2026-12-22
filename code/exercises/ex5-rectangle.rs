#[derive(Debug)]
struct Rectangle {
    width: u32,
    height: u32,
}

impl Rectangle {
    fn area(&self) -> u32 {
        self.width * self.height
    }

    fn can_hold(&self, other: &Rectangle) -> bool {
        self.width >= other.width && self.height >= other.height
    }
}

fn main() {
    let big = Rectangle {
        width: 30,
        height: 50,
    };
    let small = Rectangle {
        width: 10,
        height: 20,
    };

    println!(
        "{} holds {}: {}",
        big.area(),
        small.area(),
        big.can_hold(&small)
    );
    println!("small holds big: {}", small.can_hold(&big));
}
