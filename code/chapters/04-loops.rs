fn main() {
    let mut count = 0;
    loop {
        count += 1;
        if count == 3 {
            break;
        }
    }
    println!("count = {count}");

    let mut n = 3;
    while n > 0 {
        println!("n = {n}");
        n -= 1;
    }

    for i in 1..=3 {
        println!("i = {i}");
    }

    let mut total = 0;
    for i in [1, 2, 3, 4] {
        if i == 3 {
            continue;
        }
        total += i;
    }
    println!("total = {total}");
}
