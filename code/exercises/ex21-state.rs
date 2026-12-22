trait Phase {
    fn next(&self) -> Box<dyn Phase>;
    fn name(&self) -> &'static str;
}

struct Start;
struct Middle;
struct End;

impl Phase for Start {
    fn next(&self) -> Box<dyn Phase> {
        Box::new(Middle)
    }

    fn name(&self) -> &'static str {
        "start"
    }
}

impl Phase for Middle {
    fn next(&self) -> Box<dyn Phase> {
        Box::new(End)
    }

    fn name(&self) -> &'static str {
        "middle"
    }
}

impl Phase for End {
    fn next(&self) -> Box<dyn Phase> {
        Box::new(End)
    }

    fn name(&self) -> &'static str {
        "end"
    }
}

fn main() {
    let mut phase: Box<dyn Phase> = Box::new(Start);
    let mut steps = 0;

    while phase.name() != "end" {
        println!("{}", phase.name());
        phase = phase.next();
        steps += 1;
    }

    println!("last: {}", phase.name());
    println!("steps: {steps}");
}
