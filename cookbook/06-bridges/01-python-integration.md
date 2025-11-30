# 🐍 Python интеграция

Използване на Python библиотеки (NumPy, Pandas) от ЖАР.

## Проблем

Искаме да:
- Викаме Python функции от ЖАР
- Използваме NumPy за числени изчисления
- Обработваме данни с Pandas

## Решение

```zhar
импортирай python от мостове

# ============================================================
# Базова Python интеграция
# ============================================================

# Импортиране на Python модул
нека np = python.импортирай("numpy")
нека pd = python.импортирай("pandas")
нека plt = python.импортирай("matplotlib.pyplot")

# Изпълнение на Python код
python.изпълни("""
import sys
print(f"Python version: {sys.version}")
""")

# ============================================================
# NumPy операции
# ============================================================

# Създаване на масиви
нека масив = np.array([1, 2, 3, 4, 5])
печат("NumPy масив:", масив)

# Математически операции
нека квадрати = np.square(масив)
печат("Квадрати:", квадрати)

нека сума = np.sum(масив)
печат("Сума:", сума)

нека средно = np.mean(масив)
печат("Средно:", средно)

# Матрици
нека матрица = np.array([
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
])

нека транспонирана = np.transpose(матрица)
печат("Транспонирана:")
печат(транспонирана)

# Линейна алгебра
нека A = np.array([[1, 2], [3, 4]])
нека B = np.array([[5, 6], [7, 8]])
нека произведение = np.dot(A, B)
печат("Матрично произведение:")
печат(произведение)

# Статистика
нека данни = np.random.normal(0, 1, 1000)
печат("Стандартно отклонение:", np.std(данни))
печат("Минимум:", np.min(данни))
печат("Максимум:", np.max(данни))

# ============================================================
# Pandas операции
# ============================================================

# Създаване на DataFrame
нека df = pd.DataFrame({
    "име": ["Иван", "Мария", "Петър", "Елена"],
    "възраст": [25, 30, 22, 28],
    "град": ["София", "Пловдив", "София", "Варна"],
    "заплата": [2500, 3200, 2100, 2800]
})

печат("\nDataFrame:")
печат(df)

# Филтриране
нека софия = df[df["град"] == "София"]
печат("\nОт София:")
печат(софия)

# Групиране
нека по_градове = df.groupby("град")["заплата"].mean()
печат("\nСредна заплата по градове:")
печат(по_градове)

# Сортиране
нека сортиран = df.sort_values("заплата", ascending = лъжа)
печат("\nСортирани по заплата:")
печат(сортиран)

# Добавяне на колона
df["бонус"] = df["заплата"] * 0.1
печат("\nС бонус:")
печат(df)

# ============================================================
# Четене/записване на данни
# ============================================================

# CSV
df.to_csv("служители.csv", index = лъжа)
нека прочетен_df = pd.read_csv("служители.csv")

# Excel (изисква openpyxl)
# df.to_excel("служители.xlsx", index = лъжа)

# JSON
нека json_данни = df.to_json(orient = "records")
печат("\nJSON:")
печат(json_данни)

# ============================================================
# Визуализация с Matplotlib
# ============================================================

# Линейна графика
нека x = np.linspace(0, 10, 100)
нека y = np.sin(x)

plt.figure(figsize = (10, 6))
plt.plot(x, y, label = "sin(x)")
plt.xlabel("x")
plt.ylabel("y")
plt.title("Синусоида")
plt.legend()
plt.grid(истина)
plt.savefig("sinusoid.png")
plt.close()

печат("Графиката е записана в sinusoid.png")

# Хистограма
plt.figure(figsize = (10, 6))
plt.hist(данни, bins = 30, edgecolor = "black")
plt.xlabel("Стойност")
plt.ylabel("Честота")
plt.title("Нормално разпределение")
plt.savefig("histogram.png")
plt.close()

# Bar chart
plt.figure(figsize = (8, 5))
plt.bar(df["име"], df["заплата"], color = "steelblue")
plt.xlabel("Служител")
plt.ylabel("Заплата (лв)")
plt.title("Заплати на служители")
plt.savefig("salaries.png")
plt.close()

# ============================================================
# Машинно обучение с scikit-learn
# ============================================================

нека sklearn = python.импортирай("sklearn")
нека train_test_split = python.импортирай("sklearn.model_selection").train_test_split
нека LinearRegression = python.импортирай("sklearn.linear_model").LinearRegression

# Подготовка на данни
нека X = np.array([[1], [2], [3], [4], [5]])
нека y = np.array([2.1, 4.2, 5.8, 8.1, 9.9])

# Разделяне на train/test
нека X_train, X_test, y_train, y_test = train_test_split(X, y, test_size = 0.2)

# Обучение на модел
нека модел = LinearRegression()
модел.fit(X_train, y_train)

# Предсказване
нека предсказания = модел.predict(X_test)
печат("Предсказания:", предсказания)

# Коефициенти
печат("Коефициент:", модел.coef_)
печат("Intercept:", модел.intercept_)

# ============================================================
# Помощни функции
# ============================================================

функция numpy_към_списък(np_array)
    """Конвертира NumPy масив към ЖАР списък."""
    връщай np_array.tolist()
край

функция списък_към_numpy(списък)
    """Конвертира ЖАР списък към NumPy масив."""
    връщай np.array(списък)
край

функция df_към_речници(dataframe)
    """Конвертира DataFrame към списък от речници."""
    връщай dataframe.to_dict(orient = "records")
край

# Примерна употреба
нека zhar_списък = numpy_към_списък(масив)
печат("ЖАР списък:", zhar_списък)

нека записи = df_към_речници(df)
за запис в записи прави
    печат(запис)
край
```

## Обяснение

1. **python.импортирай()** - Импортира Python модул
2. **python.изпълни()** - Изпълнява Python код директно
3. **Прозрачни обекти** - Python обектите работят директно в ЖАР
4. **Автоматична конверсия** - Типовете се конвертират автоматично

## Изисквания

```bash
pip install numpy pandas matplotlib scikit-learn
```

## Вариации

### Асинхронен Python

```zhar
нека asyncio = python.импортирай("asyncio")

# Дефиниране на async функция в Python
python.изпълни("""
async def fetch_data(url):
    import aiohttp
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()
""")

# Изпълнение
нека резултат = asyncio.run(python.fetch_data("https://api.example.com/data"))
```

### Python клас в ЖАР

```zhar
# Дефиниране на Python клас
python.изпълни("""
class DataProcessor:
    def __init__(self, data):
        self.data = data
    
    def process(self):
        return [x * 2 for x in self.data]
    
    def summary(self):
        return {
            'count': len(self.data),
            'sum': sum(self.data),
            'mean': sum(self.data) / len(self.data)
        }
""")

# Използване
нека processor = python.DataProcessor([1, 2, 3, 4, 5])
печат(processor.process())   # [2, 4, 6, 8, 10]
печат(processor.summary())   # {'count': 5, 'sum': 15, 'mean': 3.0}
```

