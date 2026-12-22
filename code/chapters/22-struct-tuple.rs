struct Point(f64, f64);

struct Always;

fn main() {
    let origin = Point(0.0, 0.0);
    let Point(x, y) = origin;
    println!("x = {x}, y = {y}");

    let p = Point(3.0, 4.0);
    println!("point = ({}, {})", p.0, p.1);

    let _unit = Always;
}
