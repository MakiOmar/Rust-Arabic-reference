mod outer {
    pub mod inner {
        pub fn value() -> i32 {
            7
        }

        pub fn doubled() -> i32 {
            super::helper() * 2
        }
    }

    fn helper() -> i32 {
        21
    }

    pub use inner::value;
}

use outer::inner::doubled;

fn main() {
    println!("value: {}", outer::value());
    println!("doubled: {}", doubled());

    use outer::inner;
    println!("direct: {}", inner::value());
}
