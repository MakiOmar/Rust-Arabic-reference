trait Area {
    type Unit;

    fn area(&self) -> Self::Unit;
}

struct Rectangle {
    width: f64,
    height: f64,
}

struct Square {
    side: f64,
}

impl Area for Rectangle {
    type Unit = f64;

    fn area(&self) -> Self::Unit {
        self.width * self.height
    }
}

impl Area for Square {
    type Unit = f64;

    fn area(&self) -> Self::Unit {
        self.side * self.side
    }
}

fn total<A: Area<Unit = f64>>(shapes: &[A]) -> f64 {
    shapes.iter().map(|s| s.area()).sum()
}

fn main() {
    let rects = [
        Rectangle {
            width: 2.0,
            height: 3.0,
        },
        Rectangle {
            width: 1.0,
            height: 5.0,
        },
    ];
    let squares = [Square { side: 2.0 }, Square { side: 3.0 }];

    println!("rectangles: {}", total(&rects));
    println!("squares: {}", total(&squares));
}
