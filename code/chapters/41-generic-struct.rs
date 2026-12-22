struct Point<T> {
    x: T,
    y: T,
}

impl<T> Point<T> {
    fn x(&self) -> &T {
        &self.x
    }
}

impl Point<f64> {
    fn origin() -> Point<f64> {
        Point { x: 0.0, y: 0.0 }
    }
}

fn main() {
    let whole = Point { x: 5, y: 7 };
    let fractional = Point { x: 1.5, y: 2.5 };
    let zero = Point::origin();

    println!("{} {}", whole.x(), fractional.x());
    println!("{} {}", zero.x, zero.y);
}
