use std::future::Future;
use std::task::{Context, Poll, RawWaker, RawWakerVTable, Waker};

fn noop_waker() -> Waker {
    fn clone(_: *const ()) -> RawWaker {
        RawWaker::new(std::ptr::null(), &VTABLE)
    }
    fn nothing(_: *const ()) {}
    static VTABLE: RawWakerVTable =
        RawWakerVTable::new(clone, nothing, nothing, nothing);
    unsafe { Waker::from_raw(RawWaker::new(std::ptr::null(), &VTABLE)) }
}

fn block_on<F: Future>(future: F) -> F::Output {
    let waker = noop_waker();
    let mut cx = Context::from_waker(&waker);
    let mut future = Box::pin(future);
    loop {
        match future.as_mut().poll(&mut cx) {
            Poll::Ready(value) => return value,
            Poll::Pending => std::thread::yield_now(),
        }
    }
}

async fn first_number(text: &str) -> Result<i32, String> {
    let word = text
        .split_whitespace()
        .next()
        .ok_or_else(|| String::from("empty"))?;
    word.parse::<i32>().map_err(|_| format!("bad: {word}"))
}

fn main() {
    println!("{:?}", block_on(first_number("42 rest")));
    println!("{:?}", block_on(first_number("no numbers")));
    println!("{:?}", block_on(first_number("")));
}
