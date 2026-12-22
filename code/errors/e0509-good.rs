struct Holder {
    value: String,
}

impl Drop for Holder {
    fn drop(&mut self) {
        println!("dropping {}", self.value);
    }
}

fn main() {
    let holder = Holder {
        value: String::from("data"),
    };
    let taken = holder.value.clone();
    println!("{taken}");
}
