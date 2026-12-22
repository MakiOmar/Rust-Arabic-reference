mod bank {
    pub struct Account {
        owner: String,
        balance: u32,
    }

    impl Account {
        pub fn new(owner: &str) -> Self {
            Self {
                owner: owner.to_string(),
                balance: 0,
            }
        }

        pub fn deposit(&mut self, amount: u32) {
            self.balance += amount;
        }

        pub fn balance(&self) -> u32 {
            self.balance
        }

        pub fn owner(&self) -> &str {
            &self.owner
        }
    }
}

fn main() {
    let mut account = bank::Account::new("Omar");
    account.deposit(50);
    println!("{} has {}", account.owner(), account.balance());
}
