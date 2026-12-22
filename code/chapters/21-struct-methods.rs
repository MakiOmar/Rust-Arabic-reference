struct Rectangle {
    width: u32,
    height: u32,
}

impl Rectangle {
    fn new(width: u32, height: u32) -> Self {
        Self { width, height }
    }

    fn area(&self) -> u32 {
        self.width * self.height
    }

    fn scale(&mut self, factor: u32) {
        self.width *= factor;
        self.height *= factor;
    }

    fn into_square(self) -> Rectangle {
        let side = self.width.max(self.height);
        Rectangle::new(side, side)
    }
}

fn main() {
    let mut rect = Rectangle::new(3, 4);
    println!("area = {}", rect.area());

    rect.scale(2);
    println!("area after scale = {}", rect.area());

    let square = rect.into_square();
    println!("square = {}x{}", square.width, square.height);

    // println!("{}", rect.area()); // E0382: rect was moved into into_square
}
