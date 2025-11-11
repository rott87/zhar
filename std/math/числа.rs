//! Математически функции
//!
//! Стабилен API v1.0.0

/// Квадратен корен
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека х = math.sqrt(25)  // 5.0
/// ```
pub fn sqrt(x: f64) -> f64 {
    x.sqrt()
}

/// Степенуване
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека х = math.pow(2, 3)  // 8.0
/// ```
pub fn pow(base: f64, exponent: f64) -> f64 {
    base.powf(exponent)
}

/// Закръгляване
///
/// # Стабилност
/// Стабилен API v1.0.0
///
/// # Пример
/// ```zhar
/// нека х = math.round(3.7)  // 4.0
/// ```
pub fn round(x: f64) -> f64 {
    x.round()
}

/// Математическа константа π (пи)
///
/// # Стабилност
/// Стабилен API v1.0.0
pub const ПИ: f64 = std::f64::consts::PI;

/// Математическа константа e
///
/// # Стабилност
/// Стабилен API v1.0.0
pub const Е: f64 = std::f64::consts::E;

/// Вектор тип
///
/// # Стабилност
/// Стабилен API v1.0.0
#[derive(Debug, Clone)]
pub struct Вектор {
    pub x: f64,
    pub y: f64,
    pub z: Option<f64>,
}

impl Вектор {
    /// Създава 2D вектор
    pub fn нов_2d(x: f64, y: f64) -> Self {
        Self { x, y, z: None }
    }

    /// Създава 3D вектор
    pub fn нов_3d(x: f64, y: f64, z: f64) -> Self {
        Self { x, y, z: Some(z) }
    }

    /// Връща дължината на вектора
    pub fn дължина(&self) -> f64 {
        match self.z {
            Some(z) => (self.x * self.x + self.y * self.y + z * z).sqrt(),
            None => (self.x * self.x + self.y * self.y).sqrt(),
        }
    }
}

/// Матрица тип
///
/// # Стабилност
/// Стабилен API v1.0.0
#[derive(Debug, Clone)]
pub struct Матрица {
    pub данни: Vec<Vec<f64>>,
    pub редове: usize,
    pub колони: usize,
}

impl Матрица {
    /// Създава нова матрица
    pub fn нова(данни: Vec<Vec<f64>>) -> Self {
        let редове = данни.len();
        let колони = данни.first().map(|r| r.len()).unwrap_or(0);
        Self { данни, редове, колони }
    }

    /// Умножава две матрици
    pub fn умножи(&self, друга: &Матрица) -> Option<Матрица> {
        if self.колони != друга.редове {
            return None;
        }
        let mut резултат = vec![vec![0.0; друга.колони]; self.редове];
        for i in 0..self.редове {
            for j in 0..друга.колони {
                for k in 0..self.колони {
                    резултат[i][j] += self.данни[i][k] * друга.данни[k][j];
                }
            }
        }
        Some(Матрица::нова(резултат))
    }
}

