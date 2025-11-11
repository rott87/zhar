//! Разширена типова библиотека
//!
//! Стабилен API v1.0.0

/// Точка в 2D пространство
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека точка = Точка { x: 1.0, y: 2.0 }
/// печат(точка.x)
/// ```
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Точка {
    pub x: f64,
    pub y: f64,
}

impl Точка {
    /// Създава нова точка
    pub fn нова(x: f64, y: f64) -> Self {
        Self { x, y }
    }

    /// Връща разстоянието до друга точка
    pub fn разстояние_до(&self, друга: &Точка) -> f64 {
        let dx = self.x - друга.x;
        let dy = self.y - друга.y;
        (dx * dx + dy * dy).sqrt()
    }

    /// Връща разстоянието до началото
    pub fn разстояние_до_начало(&self) -> f64 {
        (self.x * self.x + self.y * self.y).sqrt()
    }
}

/// Резултат тип - успех или грешка
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека резултат: Резултат[цяло, низ] = Добре(5)
/// ако резултат е Добре(стойност) {
///     печат(стойност)
/// }
/// ```
#[derive(Debug, Clone, PartialEq)]
pub enum Резултат<T, E> {
    /// Успешен резултат
    Добре(T),
    /// Грешка
    Грешка(E),
}

impl<T, E> Резултат<T, E> {
    /// Връща стойността при успех, иначе panic
    pub fn unwrap(self) -> T {
        match self {
            Резултат::Добре(val) => val,
            Резултат::Грешка(_) => panic!("unwrap на Резултат::Грешка"),
        }
    }

    /// Връща стойността при успех, иначе default стойност
    pub fn unwrap_or(self, default: T) -> T {
        match self {
            Резултат::Добре(val) => val,
            Резултат::Грешка(_) => default,
        }
    }

    /// Връща стойността при успех, иначе извиква функция
    pub fn unwrap_or_else<F>(self, f: F) -> T
    where
        F: FnOnce(E) -> T,
    {
        match self {
            Резултат::Добре(val) => val,
            Резултат::Грешка(err) => f(err),
        }
    }

    /// Мапва успешната стойност
    pub fn map<U, F>(self, f: F) -> Резултат<U, E>
    where
        F: FnOnce(T) -> U,
    {
        match self {
            Резултат::Добре(val) => Резултат::Добре(f(val)),
            Резултат::Грешка(err) => Резултат::Грешка(err),
        }
    }

    /// Мапва грешката
    pub fn map_err<F, O>(self, f: F) -> Резултат<T, O>
    where
        F: FnOnce(E) -> O,
    {
        match self {
            Резултат::Добре(val) => Резултат::Добре(val),
            Резултат::Грешка(err) => Резултат::Грешка(f(err)),
        }
    }

    /// Проверява дали е успех
    pub fn е_добре(&self) -> bool {
        matches!(self, Резултат::Добре(_))
    }

    /// Проверява дали е грешка
    pub fn е_грешка(&self) -> bool {
        matches!(self, Резултат::Грешка(_))
    }
}

/// Вектор тип - динамичен масив
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека вектор: Вектор[цяло] = Вектор.нов()
/// вектор.добави(1)
/// вектор.добави(2)
/// ```
pub type Вектор<T> = Vec<T>;

/// Множество тип - уникални елементи
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека множество: Множество[цяло] = Множество.нов()
/// множество.добави(1)
/// множество.добави(2)
/// множество.добави(1)  // Дубликат, няма да се добави
/// ```
pub type Множество<T> = std::collections::HashSet<T>;

/// Канал тип - комуникация между нишки
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека (изпращач, получател) = Канал.нов()
/// изпращач.изпрати(5)
/// нека стойност = получател.получи()
/// ```
pub struct Канал<T> {
    sender: std::sync::mpsc::Sender<T>,
    receiver: std::sync::mpsc::Receiver<T>,
}

impl<T> Канал<T> {
    /// Създава нов канал
    pub fn нов() -> (Изпращач<T>, Получател<T>) {
        let (sender, receiver) = std::sync::mpsc::channel();
        (
            Изпращач { sender },
            Получател { receiver },
        )
    }
}

/// Изпращач за канал
pub struct Изпращач<T> {
    sender: std::sync::mpsc::Sender<T>,
}

impl<T> Изпращач<T> {
    /// Изпраща стойност по канала
    pub fn изпрати(&self, value: T) -> Result<(), String> {
        self.sender
            .send(value)
            .map_err(|e| format!("Грешка при изпращане: {}", e))
    }

    /// Клонира изпращача
    pub fn клонирай(&self) -> Self {
        Self {
            sender: self.sender.clone(),
        }
    }
}

impl<T> Clone for Изпращач<T> {
    fn clone(&self) -> Self {
        Self {
            sender: self.sender.clone(),
        }
    }
}

/// Получател за канал
pub struct Получател<T> {
    receiver: std::sync::mpsc::Receiver<T>,
}

impl<T> Получател<T> {
    /// Получава стойност от канала (блокиращо)
    pub fn получи(&self) -> Result<T, String> {
        self.receiver
            .recv()
            .map_err(|e| format!("Грешка при получаване: {}", e))
    }

    /// Получава стойност от канала (неблокиращо)
    pub fn получи_неблокиращо(&self) -> Result<Option<T>, String> {
        match self.receiver.try_recv() {
            Ok(value) => Ok(Some(value)),
            Err(std::sync::mpsc::TryRecvError::Empty) => Ok(None),
            Err(e) => Err(format!("Грешка при получаване: {}", e)),
        }
    }
}

