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

async fn fetch(id: u32) -> String {
    format!("item {id}")
}

async fn parse(text: &str) -> Result<u32, String> {
    text.parse::<u32>().map_err(|_| format!("bad: {text}"))
}

async fn report() -> String {
    let first = fetch(1).await;
    let second = fetch(2).await;
    let number = parse("41").await.unwrap_or(0);
    format!("{first} / {second} / {}", number + 1)
}

fn main() {
    println!("{}", block_on(report()));
}
