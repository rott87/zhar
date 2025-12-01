# Python Bridge

Интеграция с Python библиотеки.

## Импортиране

```zhar
импортирай python от мостове

нека np = python.импортирай("numpy")
нека pd = python.импортирай("pandas")
```

## NumPy

```zhar
нека arr = np.array([1, 2, 3, 4, 5])
нека mean = np.mean(arr)
нека std = np.std(arr)
```

## Pandas

```zhar
нека df = pd.DataFrame({
    "name": ["Иван", "Мария"],
    "age": [30, 25]
})

нека filtered = df[df["age"] > 25]
```

## Matplotlib

```zhar
нека plt = python.импортирай("matplotlib.pyplot")

plt.plot([1, 2, 3], [1, 4, 9])
plt.savefig("plot.png")
```

