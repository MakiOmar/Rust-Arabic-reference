#[derive(Debug)]
enum Expr {
    Number(i32),
    Add(Box<Expr>, Box<Expr>),
    Times(Box<Expr>, Box<Expr>),
}

fn value(expr: &Expr) -> i32 {
    match expr {
        Expr::Number(n) => *n,
        Expr::Add(left, right) => value(left) + value(right),
        Expr::Times(left, right) => value(left) * value(right),
    }
}

fn main() {
    let expr = Expr::Add(
        Box::new(Expr::Number(2)),
        Box::new(Expr::Times(
            Box::new(Expr::Number(3)),
            Box::new(Expr::Number(4)),
        )),
    );
    println!("{expr:?}");
    println!("value: {}", value(&expr));
}
