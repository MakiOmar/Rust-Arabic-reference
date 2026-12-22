trait Summary {
    fn summarize(&self) -> String;
}

struct Article {
    title: String,
}

impl Summary for Article {
    fn summarize(&self) -> String {
        self.title.clone()
    }
}

fn notify<T: Summary>(item: &T) {
    println!("جديد: {}", item.summarize());
}

fn shout(item: impl Summary) {
    println!("{}!", item.summarize());
}

fn notify_all<T: Summary>(items: &[T]) {
    for item in items {
        notify(item);
    }
}

fn main() {
    let article = Article {
        title: String::from("تقرير"),
    };
    let more = vec![
        Article {
            title: String::from("أول"),
        },
        Article {
            title: String::from("ثانٍ"),
        },
    ];

    notify(&article);
    shout(Article {
        title: String::from("عاجل"),
    });
    notify_all(&more);
}
