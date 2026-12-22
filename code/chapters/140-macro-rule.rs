macro_rules! square_all {
    ($($n:expr),*) => {
        vec![$( $n * $n ),*]
    };
}

fn main() {
    let squares = square_all!(1, 2, 3, 4);
    println!("{squares:?}");

    let empty: Vec<i32> = square_all!();
    println!("{empty:?}");
}
