enum Shape {
    Circle(f64),
    Square(f64),
    Rect { w: f64, h: f64 },
}

fn main() {
    let shapes = [
        Shape::Circle(2.0),
        Shape::Square(3.0),
        Shape::Rect { w: 2.0, h: 5.0 },
    ];

    for shape in &shapes {
        println!("{}", area(shape));
    }

    let n = 7;
    match n {
        x if x % 2 == 0 => println!("{x} is even"),
        x @ 1..=9 => println!("{x} is a small odd"),
        x => println!("{x} is big"),
    }
}

fn area(shape: &Shape) -> f64 {
    match shape {
        Shape::Circle(r) if *r <= 0.0 => 0.0,
        Shape::Circle(r) => std::f64::consts::PI * r * r,
        Shape::Square(s) => s * s,
        Shape::Rect { w, h } => w * h,
    }
}
