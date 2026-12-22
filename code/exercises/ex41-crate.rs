mod app {
    pub mod storage {
        pub struct Store {
            pub items: Vec<String>,
        }

        impl Store {
            pub fn new() -> Self {
                Self { items: Vec::new() }
            }
        }
    }

    pub mod logic {
        use super::storage::Store;

        pub fn add(store: &mut Store, item: &str) {
            store.items.push(item.to_string());
        }

        pub fn count(store: &Store) -> usize {
            store.items.len()
        }
    }
}

use app::logic::{add, count};
use app::storage::Store;

fn main() {
    let mut store = Store::new();
    add(&mut store, "first");
    add(&mut store, "second");
    println!("count: {}", count(&store));
    println!("items: {:?}", store.items);
}
