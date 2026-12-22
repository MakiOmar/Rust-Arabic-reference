fn main() {
    let mut counter = 0;
    let value = loop {
        counter += 1;
        if counter == 7 {
            break counter * 6;
        }
    };
    println!("value: {value}");

    let mut found = None;
    'outer: for row in 0..3 {
        for column in 0..3 {
            if row * column == 4 {
                found = Some((row, column));
                break 'outer;
            }
        }
    }
    println!("found: {found:?}");

    let mut count = 0;
    while count < 3 {
        count += 1;
    }
    println!("count: {count}");

    for n in 1..=5 {
        if n % 2 == 0 {
            continue;
        }
        println!("odd: {n}");
    }
}
