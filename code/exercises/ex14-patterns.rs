struct Point {
    x: i32,
    y: i32,
}

enum Place {
    Home(Point),
    Work { floor: u8, desk: Point },
}

fn describe(place: &Place) -> String {
    match place {
        Place::Home(Point { x: 0, y: 0 }) => {
            String::from("home at origin")
        }
        Place::Home(Point { x, y }) => format!("home at {x},{y}"),
        Place::Work {
            floor,
            desk: Point { x, y },
        } => format!("work on floor {floor} at {x},{y}"),
    }
}

fn main() {
    let places = [
        Place::Home(Point { x: 0, y: 0 }),
        Place::Home(Point { x: 5, y: 2 }),
        Place::Work {
            floor: 3,
            desk: Point { x: 1, y: 1 },
        },
    ];

    for place in &places {
        println!("{}", describe(place));
    }
}
