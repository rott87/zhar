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

// Резултат тип е преместен в основен.rs за да се избегне дублиране
// Използвайте основен::Резултат вместо това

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
#[allow(dead_code)]
pub struct Канал<T> {
    #[allow(dead_code)]
    sender: std::sync::mpsc::Sender<T>,
    #[allow(dead_code)]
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

