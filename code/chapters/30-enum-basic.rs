enum Message {
    Quit,
    Move { x: i32, y: i32 },
    Write(String),
    ChangeColor(u8, u8, u8),
}

fn main() {
    let inbox = vec![
        Message::Quit,
        Message::Move { x: 3, y: 4 },
        Message::Write(String::from("hello")),
        Message::ChangeColor(120, 40, 19),
    ];

    for msg in &inbox {
        describe(msg);
    }
}

fn describe(msg: &Message) {
    match msg {
        Message::Quit => println!("quit"),
        Message::Move { x, y } => println!("move to {x},{y}"),
        Message::Write(text) => println!("write {text}"),
        Message::ChangeColor(r, g, b) => println!("color {r},{g},{b}"),
    }
}
