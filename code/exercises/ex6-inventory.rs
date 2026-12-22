struct Inventory {
    items: Vec<String>,
}

impl Inventory {
    fn new() -> Self {
        Self { items: Vec::new() }
    }

    fn add(&mut self, item: &str) {
        self.items.push(item.to_string());
    }

    fn remove(&mut self, item: &str) -> Option<String> {
        let index = self.items.iter().position(|x| x == item)?;
        Some(self.items.remove(index))
    }

    fn count(&self) -> usize {
        self.items.len()
    }
}

fn main() {
    let mut stock = Inventory::new();
    stock.add("keyboard");
    stock.add("mouse");

    println!("count = {}", stock.count());
    println!("removed: {:?}", stock.remove("keyboard"));
    println!("missing: {:?}", stock.remove("monitor"));
    println!("count = {}", stock.count());
}
