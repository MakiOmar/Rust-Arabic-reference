use std::cell::RefCell;
use std::rc::{Rc, Weak};

struct Parent {
    name: String,
    child: RefCell<Option<Weak<Child>>>,
}

struct Child {
    name: String,
    parent: RefCell<Option<Weak<Parent>>>,
}

fn main() {
    let parent = Rc::new(Parent {
        name: String::from("parent"),
        child: RefCell::new(None),
    });
    let child = Rc::new(Child {
        name: String::from("child"),
        parent: RefCell::new(None),
    });

    *parent.child.borrow_mut() = Some(Rc::downgrade(&child));
    *child.parent.borrow_mut() = Some(Rc::downgrade(&parent));

    println!("parent strong: {}", Rc::strong_count(&parent));
    println!("child strong: {}", Rc::strong_count(&child));
    println!("child name: {}", child.name);

    let back = child.parent.borrow().as_ref().and_then(Weak::upgrade);
    match back {
        Some(parent) => println!("child sees {}", parent.name),
        None => println!("parent is gone"),
    }
}
