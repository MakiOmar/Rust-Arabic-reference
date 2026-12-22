use std::cell::RefCell;

fn main() {
    let cell = RefCell::new(0);
    *cell.borrow_mut() += 1;
    println!("after one change: {}", cell.borrow());

    let held = cell.borrow_mut();
    match cell.try_borrow_mut() {
        Ok(_) => println!("second change allowed"),
        Err(error) => println!("refused: {error}"),
    }
    drop(held);

    println!("after release: {}", cell.borrow());
}
