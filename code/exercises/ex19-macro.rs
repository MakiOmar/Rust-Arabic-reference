macro_rules! total {
    ($($n:expr),+ $(,)?) => {
        0 $(+ $n)+
    };
}

fn main() {
    println!("{}", total!(1, 2, 3));
    println!("{}", total!(5));
}
