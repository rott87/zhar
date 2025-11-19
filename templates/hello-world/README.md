# Hello World Template (ЖАР)

```
templates/
└── hello-world/
    ├── README.md
    └── hello_world.zhar
```

## Използване

```bash
cp -R templates/hello-world my-hello
cd my-hello
zhar run hello_world.zhar
```

Примерният код показва:

- конзолен `печат`
- дефиниране на функция `Основна`
- извикване на entry point

Използвайте го като базов scaffold за `zhar init --template hello-world` (предстояща команда).

