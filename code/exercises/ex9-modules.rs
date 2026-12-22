mod store {
    pub mod items {
        pub fn names() -> Vec<String> {
            vec![String::from("pen"), String::from("book")]
        }
    }

    pub fn count() -> usize {
        items::names().len()
    }
}

fn main() {
    println!("items = {:?}", store::items::names());
    println!("count = {}", store::count());
}
