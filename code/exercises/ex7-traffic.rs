#[derive(Debug, PartialEq)]
enum Light {
    Red,
    Yellow,
    Green,
}

impl Light {
    fn next(&self) -> Light {
        match self {
            Light::Red => Light::Green,
            Light::Yellow => Light::Red,
            Light::Green => Light::Yellow,
        }
    }

    fn wait_seconds(&self) -> u32 {
        match self {
            Light::Red => 30,
            Light::Yellow => 3,
            Light::Green => 25,
        }
    }
}

fn main() {
    let mut light = Light::Red;
    for _ in 0..3 {
        println!("{light:?} for {}s", light.wait_seconds());
        light = light.next();
    }
}
