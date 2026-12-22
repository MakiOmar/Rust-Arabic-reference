trait Store {
    type Item;

    fn put(&mut self, item: Self::Item);
    fn count(&self) -> usize;
}

struct Names {
    items: Vec<String>,
}

impl Store for Names {
    type Item = String;

    fn put(&mut self, item: Self::Item) {
        self.items.push(item);
    }

    fn count(&self) -> usize {
        self.items.len()
    }
}

fn fill<S: Store<Item = String>>(store: &mut S) {
    store.put(String::from("first"));
    store.put(String::from("second"));
}

fn main() {
    let mut names = Names { items: Vec::new() };
    fill(&mut names);
    println!("count: {}", names.count());
    println!("{:?}", names.items);
}
