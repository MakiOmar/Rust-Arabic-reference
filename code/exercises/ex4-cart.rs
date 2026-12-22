#[derive(Default)]
struct Cart {
    items: Vec<String>,
}

impl Cart {
    fn add(&mut self, item: &str) {
        self.items.push(item.to_string());
    }

    fn count(&self) -> usize {
        self.items.len()
    }
}

fn main() {
    let mut cart = Cart::default();

    cart.add("book");
    cart.add("pen");

    println!("{} items", cart.count());
}
