trait Summary {
    fn title(&self) -> &'static str;
    fn lines(&self) -> usize;
}

struct Article {
    body: String,
}

struct Note {
    body: String,
}

impl Summary for Article {
    fn title(&self) -> &'static str {
        "article"
    }

    fn lines(&self) -> usize {
        self.body.lines().count()
    }
}

impl Summary for Note {
    fn title(&self) -> &'static str {
        "note"
    }

    fn lines(&self) -> usize {
        self.body.lines().count()
    }
}

fn main() {
    let items: Vec<Box<dyn Summary>> = vec![
        Box::new(Article {
            body: String::from("one\ntwo\nthree"),
        }),
        Box::new(Note {
            body: String::from("only one"),
        }),
    ];

    let mut total = 0;
    for item in &items {
        println!("{}: {}", item.title(), item.lines());
        total += item.lines();
    }
    println!("total lines: {total}");
}
