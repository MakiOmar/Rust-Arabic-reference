#[derive(Debug)]
struct Task {
    title: String,
    done: bool,
}

fn first_open(tasks: &[Task]) -> Option<&Task> {
    tasks.iter().find(|task| !task.done)
}

fn main() {
    let tasks = vec![
        Task {
            title: String::from("read"),
            done: true,
        },
        Task {
            title: String::from("write"),
            done: false,
        },
    ];

    match first_open(&tasks) {
        Some(task) => println!("next: {}", task.title),
        None => println!("nothing left"),
    }

    println!(
        "open tasks: {}",
        tasks.iter().filter(|t| !t.done).count()
    );
}
