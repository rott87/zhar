# Машинно обучение (ML)

ЖАР 2.0 включва вграден **ML framework** с native ускорение за създаване и обучение на нейронни мрежи директно на български език.

## 🧠 Преглед

### ML архитектура
```
┌────────────────┐    ┌─────────────────┐    ┌──────────────────┐
│   ЖАР ML API   │───▶│  Native Kernels │───▶│   Hardware       │
│                │    │                 │    │                  │
│ Dense, ReLU    │    │ C++/Go backends │    │ CPU Parallel     │
│ Sequential     │    │ matmul, relu    │    │ OpenMP/goroutines│
└────────────────┘    └─────────────────┘    └──────────────────┘
```

### Ключови компоненти
- **Layers** (`Dense`, `Activation`, `Dropout`)
- **Models** (`Sequential`, `Functional`)  
- **Optimizers** (`SGD`, `Adam`, `AdaGrad`)
- **Loss functions** (`MSE`, `CrossEntropy`)
- **Native acceleration** (автоматично)

## 🏗️ Основни слоеве

### Dense (Fully Connected) Layer
```zhar
от ml внос Dense

# Създаване на dense layer
слой = Dense(
    input_size=784,      # Входни неврони
    output_size=128,     # Изходни неврони
    activation="relu",   # Активационна функция
    use_bias=Истина      # Bias терм
)

# Forward pass
вход = създай_matrix(32, 784)    # batch_size=32
изход = слой.forward(вход)
Печат(f"Изходна форма: {изход.shape}")  # (32, 128)

# Параметри на слоя
Печат(f"Weights: {слой.weights.shape}")  # (784, 128)
Печат(f"Bias: {слой.bias.shape}")        # (128,)
```

### Activation Functions
```zhar
от ml внос Activation

# Различни активации
relu_слой = Activation("relu")
sigmoid_слой = Activation("sigmoid") 
tanh_слой = Activation("tanh")
softmax_слой = Activation("softmax")

# Използване
данни = [[-1, 0, 1, 2]]
relu_резултат = relu_слой.forward(данни)     # [0, 0, 1, 2]
sigmoid_резултат = sigmoid_слой.forward(данни) # sigmoid стойности
```

### Dropout Layer
```zhar
от ml внос Dropout

# Dropout за regularization
dropout = Dropout(rate=0.2)  # 20% от невроните се изключват

# По време на обучение
dropout.training = Истина
изход_train = dropout.forward(вход)

# По време на inference
dropout.training = Лъжа  
изход_eval = dropout.forward(вход)
```

## 🏭 Sequential Model

### Създаване на мрежа
```zhar
от ml внос Sequential, Dense, Activation, Dropout

# Построяване на мрежа
модел = Sequential([
    Dense(784, 512),
    Activation("relu"),
    Dropout(0.3),
    
    Dense(512, 256),  
    Activation("relu"),
    Dropout(0.3),
    
    Dense(256, 10),
    Activation("softmax")
])

# Преглед на модела
модел.summary()
```

### Training Loop
```zhar
от ml внос MSE, SGD
от ml.utils внос train_test_split

# Подготовка на данни
X_train, X_test, y_train, y_test = train_test_split(
    данни, етикети, test_size=0.2
)

# Конфигуриране на модела
модел.compile(
    optimizer=SGD(learning_rate=0.01),
    loss=MSE(),
    metrics=["accuracy"]
)

# Обучение  
история = модел.fit(
    X_train, y_train,
    epochs=100,
    batch_size=32,
    validation_data=(X_test, y_test),
    verbose=Истина
)

# Оценка
тест_загуба, тест_точност = модел.evaluate(X_test, y_test)
Печат(f"Тестова точност: {тест_точност:.3f}")
```

## 🚀 Native ускорение

### Автоматично използване
```zhar
# Dense layers използват native matmul автоматично
слой = Dense(1000, 1000)
вход = създай_random_matrix(64, 1000)

# Това използва C++/Go backend под капака
изход = слой.forward(вход)  # 10-50x по-бързо!

# Activation functions също
relu = Activation("relu")
данни = създай_random_matrix(1000, 1000)
резултат = relu.forward(данни)  # Native ReLU
```

### Manual контрол
```zhar
от KERNELS внос matmul, relu

# Директно използване на native kernels
А = [[1, 2, 3], [4, 5, 6]]
Б = [[7, 8], [9, 10], [11, 12]]
Ц = matmul(А, Б)  # Native matrix multiplication

данни = [-1, 0, 1, -2, 3]
резултат = relu(данни)  # Native ReLU activation
```

## 📊 Optimizers

### SGD (Stochastic Gradient Descent)
```zhar
от ml внос SGD

optimizer = SGD(
    learning_rate=0.01,
    momentum=0.9,
    weight_decay=1e-4
)

# Използване в model
модел.compile(optimizer=optimizer, ...)
```

### Adam Optimizer  
```zhar
от ml внос Adam

optimizer = Adam(
    learning_rate=0.001,
    beta1=0.9,
    beta2=0.999,  
    epsilon=1e-8
)
```

### Custom Optimizer
```zhar
клас MyOptimizer:
    функция __init__(себе си, learning_rate):
        себе_си.lr = learning_rate
    
    функция update(себе си, params, grads):
        за param, grad В zip(params, grads):
            param -= себе_си.lr * grad
```

## 📈 Loss Functions

### Mean Squared Error
```zhar
от ml внос MSE

loss_fn = MSE()
предсказания = модел.forward(X)
загуба = loss_fn(y_true, предсказания)
```

### Cross Entropy  
```zhar
от ml внос CrossEntropy

# За класификация
loss_fn = CrossEntropy()
logits = модел.forward(X)
загуба = loss_fn(y_true, logits)

# Sparse cross entropy (integer labels)
от ml внос SparseCrossEntropy
sparse_loss = SparseCrossEntropy()
```

### Custom Loss
```zhar
клас HuberLoss:
    функция __init__(себе си, delta=1.0):
        себе_си.delta = delta
    
    функция __call__(себе си, y_true, y_pred):
        error = y_true - y_pred
        ако abs(error) <= себе_си.delta:
            връща 0.5 * error ** 2
        иначе:
            връща себе_си.delta * abs(error) - 0.5 * себе_си.delta ** 2
```

## 🎯 Практически примери

### MNIST Classification
```zhar
от ml внос Sequential, Dense, Activation
от ml.datasets внос load_mnist
от ml.utils внос to_categorical

# Зареждане на данни
(X_train, y_train), (X_test, y_test) = load_mnist()

# Preprocessing
X_train = X_train.reshape(-1, 784) / 255.0
X_test = X_test.reshape(-1, 784) / 255.0
y_train = to_categorical(y_train, 10)
y_test = to_categorical(y_test, 10)

# Модел
модел = Sequential([
    Dense(784, 128),
    Activation("relu"),
    Dense(128, 64),
    Activation("relu"),
    Dense(64, 10),
    Activation("softmax")
])

# Компилиране и обучение
модел.compile(
    optimizer="adam",
    loss="categorical_crossentropy", 
    metrics=["accuracy"]
)

модел.fit(X_train, y_train, epochs=20, batch_size=128)

# Тестване
точност = модел.evaluate(X_test, y_test)
Печат(f"Финална точност: {точност:.3f}")
```

### Regression пример
```zhar
от ml внос Sequential, Dense
от ml.datasets внос make_regression

# Създаване на regression данни
X, y = make_regression(n_samples=1000, n_features=10, noise=0.1)

# Модел за regression
модел = Sequential([
    Dense(10, 64),
    Activation("relu"),
    Dense(64, 32),  
    Activation("relu"),
    Dense(32, 1)  # Един изход за regression
])

модел.compile(optimizer="sgd", loss="mse", metrics=["mae"])
модел.fit(X, y, epochs=100, validation_split=0.2)
```

### Transfer Learning
```zhar
от ml.pretrained внос load_resnet18

# Зареждане на предварително обучен модел
base_model = load_resnet18(pretrained=Истина)

# Замразяване на weights
за layer В base_model.layers[:-1]:
    layer.trainable = Лъжа

# Добавяне на custom head
модел = Sequential([
    base_model,
    Dense(1000, 128),
    Activation("relu"), 
    Dropout(0.5),
    Dense(128, num_classes),
    Activation("softmax")
])
```

## 🔬 Model Evaluation

### Metrics
```zhar
от ml.metrics внос accuracy, precision, recall, f1_score

предсказания = модел.predict(X_test)
y_pred = argmax(предсказания, axis=1)
y_true = argmax(y_test, axis=1)

точност = accuracy(y_true, y_pred)
прецизност = precision(y_true, y_pred, average="macro")
recall_score = recall(y_true, y_pred, average="macro")
f1 = f1_score(y_true, y_pred, average="macro")

Печат(f"Точност: {точност:.3f}")
Печат(f"Прецизност: {прецизност:.3f}")
Печат(f"Recall: {recall_score:.3f}")
Печат(f"F1-Score: {f1:.3f}")
```

### Confusion Matrix
```zhar
от ml.metrics внос confusion_matrix
от ml.visualization внос plot_confusion_matrix

cm = confusion_matrix(y_true, y_pred)
plot_confusion_matrix(cm, class_names=["клас_0", "клас_1", ...])
```

## 💾 Model Saving/Loading

### Запазване на модел
```zhar
# Запазване на цял модел
модел.save("my_model.zhar")

# Запазване само на weights
модел.save_weights("model_weights.h5")

# Export към различни формати
модел.export("model.onnx", format="onnx")
модел.export("model.tflite", format="tflite")
```

### Зареждане на модел
```zhar
от ml внос load_model

# Зареждане на цял модел
модел = load_model("my_model.zhar")

# Зареждане само на weights
модел = Sequential([...])  # същата архитектура
модел.load_weights("model_weights.h5")
```

## 🚀 Performance оптимизация

### Batch processing
```zhar
# Оптимизиран batch inference
def predict_batched(модел, данни, batch_size=128):
    резултати = []
    за i В range(0, len(данни), batch_size):
        batch = данни[i:i+batch_size]
        pred = модел.predict(batch)
        резултати.append(pred)
    връща concatenate(резултати)
```

### Memory management
```zhar
# Gradient checkpointing за големи модели
модел.enable_gradient_checkpointing()

# Mixed precision training
от ml внос MixedPrecisionTrainer
trainer = MixedPrecisionTrainer(модел)
trainer.fit(X_train, y_train)
```

---

**Следващо**: [Performance Optimization](performance.md)