trait State {
    fn next(&self) -> Box<dyn State>;
    fn name(&self) -> &'static str;
}

struct Draft;
struct Review;
struct Published;

impl State for Draft {
    fn next(&self) -> Box<dyn State> {
        Box::new(Review)
    }

    fn name(&self) -> &'static str {
        "draft"
    }
}

impl State for Review {
    fn next(&self) -> Box<dyn State> {
        Box::new(Published)
    }

    fn name(&self) -> &'static str {
        "review"
    }
}

impl State for Published {
    fn next(&self) -> Box<dyn State> {
        Box::new(Published)
    }

    fn name(&self) -> &'static str {
        "published"
    }
}

struct Post {
    state: Box<dyn State>,
}

impl Post {
    fn new() -> Self {
        Self {
            state: Box::new(Draft),
        }
    }

    fn advance(&mut self) {
        self.state = self.state.next();
    }

    fn state(&self) -> &'static str {
        self.state.name()
    }
}

fn main() {
    let mut post = Post::new();
    println!("{}", post.state());
    post.advance();
    println!("{}", post.state());
    post.advance();
    println!("{}", post.state());
    post.advance();
    println!("{}", post.state());
}
