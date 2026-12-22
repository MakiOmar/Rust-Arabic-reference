macro_rules! describe {
    (number $n:expr) => {
        format!("number {}", $n)
    };
    (text $t:expr) => {
        format!("text {}", $t)
    };
}

fn main() {
    println!("{}", describe!(number 3));
    println!("{}", describe!(text "hi"));
}
