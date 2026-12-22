enum Direction {
    North,
    South,
    East,
    West,
}

fn main() {
    for d in [
        Direction::North,
        Direction::South,
        Direction::East,
        Direction::West,
    ] {
        match d {
            Direction::North => println!("north"),
            Direction::South => println!("south"),
            Direction::East => println!("east"),
            Direction::West => println!("west"),
        }
    }
}
