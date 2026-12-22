mod kitchen {
    pub fn cook() {
        println!("cooking");
    }

    pub mod staff {
        pub fn count() -> u8 {
            3
        }
    }
}

fn main() {
    crate::kitchen::cook();
    let people = crate::kitchen::staff::count();
    println!("staff = {people}");
}
