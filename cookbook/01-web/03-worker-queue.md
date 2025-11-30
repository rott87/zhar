# 🔄 Worker Queue система

Създаване на background job система с workers.

## Проблем

Искаме да:
- Изпълняваме задачи асинхронно
- Имаме множество workers
- Поддържаме retry при грешки
- Следим статуса на задачите

## Решение

```zhar
импортирай uuid4, sha256 от zhar-crypto
импортирай info, error, warning от zhar-logging
импортирай към_json, разбери от zhar-json
импортирай време от стандартни

# ============================================================
# Job Status
# ============================================================

константа STATUS_PENDING = "pending"
константа STATUS_RUNNING = "running"
константа STATUS_COMPLETED = "completed"
константа STATUS_FAILED = "failed"
константа STATUS_RETRY = "retry"

# ============================================================
# Job клас
# ============================================================

клас Job
    id = ""
    тип = ""
    данни = {}
    статус = STATUS_PENDING
    резултат = неопределено
    грешка = неопределено
    опити = 0
    макс_опити = 3
    създаден = ""
    стартиран = ""
    завършен = ""
    приоритет = 0
    
    функция инициализирай(себе_си, тип, данни, макс_опити = 3, приоритет = 0)
        себе_си.id = uuid4()
        себе_си.тип = тип
        себе_си.данни = данни
        себе_си.макс_опити = макс_опити
        себе_си.приоритет = приоритет
        себе_си.създаден = време.сега_iso()
    край
    
    функция към_речник(себе_си)
        връщай {
            "id": себе_си.id,
            "type": себе_си.тип,
            "data": себе_си.данни,
            "status": себе_си.статус,
            "result": себе_си.резултат,
            "error": себе_си.грешка,
            "attempts": себе_си.опити,
            "max_attempts": себе_си.макс_опити,
            "priority": себе_си.приоритет,
            "created_at": себе_си.създаден,
            "started_at": себе_си.стартиран,
            "completed_at": себе_си.завършен
        }
    край
край

# ============================================================
# Queue клас
# ============================================================

клас Queue
    име = ""
    _jobs = []
    _completed = []
    _failed = []
    
    функция инициализирай(себе_си, име = "default")
        себе_си.име = име
        себе_си._jobs = []
        себе_си._completed = []
        себе_си._failed = []
    край
    
    функция enqueue(себе_си, job)
        """Добавя job към опашката."""
        себе_си._jobs.добави(job)
        # Сортирай по приоритет (по-висок = по-напред)
        себе_си._jobs = сортирай_по(себе_си._jobs, "приоритет", низходящо = истина)
        info("Job добавен: " + job.id + " (" + job.тип + ")")
        връщай job.id
    край
    
    функция dequeue(себе_си)
        """Взима следващия job от опашката."""
        ако дължина(себе_си._jobs) == 0 тогава
            връщай неопределено
        край
        
        нека job = себе_си._jobs[0]
        себе_си._jobs = себе_си._jobs[1:]
        връщай job
    край
    
    функция размер(себе_си)
        връщай дължина(себе_си._jobs)
    край
    
    функция празна(себе_си)
        връщай дължина(себе_си._jobs) == 0
    край
    
    функция mark_completed(себе_си, job)
        себе_си._completed.добави(job)
    край
    
    функция mark_failed(себе_си, job)
        себе_си._failed.добави(job)
    край
    
    функция stats(себе_си)
        връщай {
            "pending": дължина(себе_си._jobs),
            "completed": дължина(себе_си._completed),
            "failed": дължина(себе_си._failed)
        }
    край
край

# ============================================================
# Worker клас
# ============================================================

клас Worker
    id = ""
    queue = неопределено
    handlers = {}
    _running = лъжа
    _current_job = неопределено
    
    функция инициализирай(себе_си, queue, id = неопределено)
        себе_си.queue = queue
        себе_си.id = id или uuid4()[:8]
        себе_си.handlers = {}
    край
    
    функция register(себе_си, job_тип, handler)
        """Регистрира handler за тип job."""
        себе_си.handlers[job_тип] = handler
        връщай себе_си
    край
    
    функция process_job(себе_си, job)
        """Обработва един job."""
        нека handler = себе_си.handlers.получи(job.тип)
        
        ако не handler тогава
            error("Worker " + себе_си.id + ": Няма handler за " + job.тип)
            job.статус = STATUS_FAILED
            job.грешка = "Няма handler за " + job.тип
            себе_си.queue.mark_failed(job)
            връщай лъжа
        край
        
        job.статус = STATUS_RUNNING
        job.стартиран = време.сега_iso()
        job.опити = job.опити + 1
        
        info("Worker " + себе_си.id + ": Стартиране на " + job.id + " (опит " + низ(job.опити) + ")")
        
        опитай
            нека резултат = handler(job.данни)
            
            job.статус = STATUS_COMPLETED
            job.резултат = резултат
            job.завършен = време.сега_iso()
            себе_си.queue.mark_completed(job)
            
            info("Worker " + себе_си.id + ": Завършен " + job.id)
            връщай истина
            
        хвани грешка
            error("Worker " + себе_си.id + ": Грешка в " + job.id + " - " + грешка.съобщение)
            
            ако job.опити < job.макс_опити тогава
                job.статус = STATUS_RETRY
                job.грешка = грешка.съобщение
                # Върни в опашката за retry
                себе_си.queue.enqueue(job)
                warning("Worker " + себе_си.id + ": Retry за " + job.id)
            иначе
                job.статус = STATUS_FAILED
                job.грешка = грешка.съобщение
                job.завършен = време.сега_iso()
                себе_си.queue.mark_failed(job)
                error("Worker " + себе_си.id + ": Провал на " + job.id + " след " + низ(job.опити) + " опита")
            край
            
            връщай лъжа
        край
    край
    
    функция run_once(себе_си)
        """Обработва един job (ако има)."""
        ако себе_си.queue.празна() тогава
            връщай лъжа
        край
        
        нека job = себе_си.queue.dequeue()
        ако job тогава
            себе_си._current_job = job
            себе_си.process_job(job)
            себе_си._current_job = неопределено
            връщай истина
        край
        
        връщай лъжа
    край
    
    функция run(себе_си, poll_interval = 1)
        """Стартира worker loop."""
        себе_си._running = истина
        info("Worker " + себе_си.id + " стартиран")
        
        докато себе_си._running прави
            ако не себе_си.run_once() тогава
                # Няма jobs, изчакай
                време.изчакай(poll_interval)
            край
        край
        
        info("Worker " + себе_си.id + " спрян")
    край
    
    функция stop(себе_си)
        """Спира worker."""
        себе_си._running = лъжа
    край
край

# ============================================================
# Job Scheduler
# ============================================================

клас Scheduler
    queue = неопределено
    scheduled_jobs = []
    
    функция инициализирай(себе_си, queue)
        себе_си.queue = queue
        себе_си.scheduled_jobs = []
    край
    
    функция schedule(себе_си, job, delay_seconds)
        """Насрочва job след определено време."""
        нека run_at = време.сега_unix() + delay_seconds
        себе_си.scheduled_jobs.добави({
            "job": job,
            "run_at": run_at
        })
        info("Scheduled job " + job.id + " за след " + низ(delay_seconds) + "s")
    край
    
    функция check_scheduled(себе_си)
        """Проверява и добавя насрочени jobs."""
        нека сега = време.сега_unix()
        нека за_премахване = []
        
        за i в диапазон(0, дължина(себе_си.scheduled_jobs)) прави
            нека scheduled = себе_си.scheduled_jobs[i]
            ако сега >= scheduled["run_at"] тогава
                себе_си.queue.enqueue(scheduled["job"])
                за_премахване.добави(i)
            край
        край
        
        # Премахни добавените
        за i в за_премахване.обърни() прави
            себе_си.scheduled_jobs.премахни(i)
        край
    край
край

# ============================================================
# Примерна употреба
# ============================================================

# Създаване на queue
нека queue = нов Queue("emails")

# Създаване на worker
нека worker = нов Worker(queue)

# Регистриране на handlers
worker.register("send_email", функция(данни)
    печат("📧 Изпращане на email до: " + данни["to"])
    # Симулация на изпращане
    време.изчакай(1)
    печат("✅ Email изпратен!")
    връщай {"status": "sent", "to": данни["to"]}
край)

worker.register("process_image", функция(данни)
    печат("🖼️ Обработка на: " + данни["filename"])
    # Симулация на обработка
    време.изчакай(2)
    печат("✅ Изображение обработено!")
    връщай {"status": "processed", "filename": данни["filename"]}
край)

worker.register("generate_report", функция(данни)
    печат("📊 Генериране на отчет: " + данни["report_type"])
    # Симулация
    време.изчакай(3)
    връщай {"status": "generated", "url": "/reports/" + данни["report_type"] + ".pdf"}
край)

# Добавяне на jobs
queue.enqueue(нов Job("send_email", {
    "to": "user@example.com",
    "subject": "Добре дошли!",
    "body": "Здравейте..."
}))

queue.enqueue(нов Job("process_image", {
    "filename": "photo.jpg",
    "operations": ["resize", "watermark"]
}, приоритет = 10))  # По-висок приоритет

queue.enqueue(нов Job("generate_report", {
    "report_type": "monthly_sales"
}, макс_опити = 5))

# Стартиране на worker (в друг thread/process)
# worker.run()

# Или обработка една по една
докато не queue.празна() прави
    worker.run_once()
край

# Статистика
печат("Статистика:", queue.stats())
```

## Обяснение

1. **Job** - Представлява единична задача с данни и метаданни
2. **Queue** - FIFO опашка с приоритети
3. **Worker** - Обработва jobs с регистрирани handlers
4. **Scheduler** - Насрочва jobs за по-късно изпълнение

## Вариации

### Persistent Queue (SQLite)

```zhar
импортирай Database от zhar-sqlite

клас PersistentQueue
    db = неопределено
    
    функция инициализирай(себе_си, db_path)
        себе_си.db = нов Database(db_path)
        себе_си.db.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                type TEXT,
                data TEXT,
                status TEXT DEFAULT 'pending',
                priority INTEGER DEFAULT 0,
                attempts INTEGER DEFAULT 0,
                created_at TEXT,
                updated_at TEXT
            )
        """)
    край
    
    функция enqueue(себе_си, job)
        себе_си.db.insert("jobs", {
            "id": job.id,
            "type": job.тип,
            "data": към_json(job.данни),
            "priority": job.приоритет,
            "created_at": job.създаден
        })
    край
    
    функция dequeue(себе_си)
        нека row = себе_си.db.query_one("""
            SELECT * FROM jobs 
            WHERE status = 'pending' 
            ORDER BY priority DESC, created_at ASC 
            LIMIT 1
        """)
        
        ако row тогава
            себе_си.db.update("jobs", {"status": "running"}, "id = ?", [row["id"]])
            # Конструирай Job от row
            връщай нов Job(row["type"], разбери(row["data"]))
        край
        
        връщай неопределено
    край
край
```

### Multiple Workers

```zhar
функция start_workers(queue, брой = 4)
    нека workers = []
    
    за i в диапазон(0, брой) прави
        нека worker = нов Worker(queue, "worker-" + низ(i))
        # В реална имплементация - стартирай в отделен thread
        workers.добави(worker)
    край
    
    връщай workers
край
```

