enum Shape {
    Circle(f64),
    Square(f64),
}

fn area(shape: &Shape) -> f64 {
    match shape {
        Shape::Circle(r) => std::f64::consts::PI * r * r,
        Shape::Square(s) => s * s,
    }
}

fn main() {
    let shapes = [Shape::Circle(1.0), Shape::Square(2.0)];

    for shape in &shapes {
        println!("area: {}", area(shape));
        if let Shape::Circle(r) = shape {
            println!("circle with radius {r}");
        }
    }

    let maybe: Option<i32> = Some(7);
    let value = if let Some(n) = maybe { n * 2 } else { -1 };
    println!("value: {value}");
}
