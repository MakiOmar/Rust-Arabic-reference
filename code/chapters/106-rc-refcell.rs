use std::cell::RefCell;
use std::rc::Rc;

fn main() {
    let log = Rc::new(RefCell::new(Vec::new()));
    let writer = Rc::clone(&log);
    let reader = Rc::clone(&log);

    writer.borrow_mut().push(String::from("first"));
    writer.borrow_mut().push(String::from("second"));

    println!("shared count: {}", Rc::strong_count(&log));
    for line in reader.borrow().iter() {
        println!("line: {line}");
    }
}
