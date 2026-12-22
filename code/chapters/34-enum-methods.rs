#[derive(Debug, Clone, PartialEq)]
enum State {
    Idle,
    Running { task: String },
    Done,
}

impl State {
    fn start(&mut self, task: &str) {
        *self = State::Running {
            task: task.to_string(),
        };
    }

    fn is_done(&self) -> bool {
        matches!(self, State::Done)
    }
}

fn main() {
    let mut state = State::Idle;
    state.start("build");
    println!("{state:?}");

    state = State::Done;
    println!("done? {}", state.is_done());
}
