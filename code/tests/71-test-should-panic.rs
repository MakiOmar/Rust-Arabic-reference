fn divide(a: i32, b: i32) -> i32 {
    if b == 0 {
        panic!("لا قسمة على صفر");
    }
    a / b
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn divides_two_numbers() {
        assert_eq!(divide(10, 2), 5);
    }

    #[test]
    #[should_panic(expected = "لا قسمة على صفر")]
    fn panics_on_zero() {
        divide(1, 0);
    }
}
