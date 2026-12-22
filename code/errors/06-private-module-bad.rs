mod front_of_house {
    mod hosting {
        pub fn add_to_waitlist() {
            println!("added to the waitlist");
        }
    }
}

fn main() {
    front_of_house::hosting::add_to_waitlist();
}
