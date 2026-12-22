trait Summary {
    fn summarize(&self) -> String;
}

struct Note {
    body: String,
}

fn notify<T: Summary>(item: &T) {
    println!("{}", item.summarize());
}

fn main() {
    let note = Note {
        body: String::from("تذكير"),
    };
    notify(&note);
}
