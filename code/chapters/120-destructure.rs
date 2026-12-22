struct Point {
    x: i32,
    y: i32,
}

fn main() {
    let point = Point { x: 3, y: 4 };
    let Point { x, y } = point;
    println!("x={x} y={y}");

    let pair = (10, "ten");
    let (number, word) = pair;
    println!("{number} is {word}");

    let Point { x: first, .. } = point;
    println!("first: {first}");
}
