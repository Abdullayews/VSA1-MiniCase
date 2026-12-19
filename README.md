# Fərdi Tətbiqi Portfolio və Mini-Case Layihəsi (10 bal)
**Seçilmiş Mini-Case:** Variant B — *E-Ticarət Platformasında Məhsul Axtarışı və Çeşidləmə Mühərriki*  
**Son təhvil tarixi:** 20 dekabr 2026

---

## Qısa Xülasə və İcra Qaydası

Bu repozitoriya semestr ərzində öyrənilən verilənlər strukturlarının və alqoritmlərinin praktiki portfoliosunu (I Hissə) və **Variant B** üzrə qurulmuş məhsul çeşidləmə/axtarış mühərrikini (II Hissə) birləşdirir. Bütün əsas alqoritmlər hazır çeşidləmə/axtarış kitabxanalarından (`list.sort()`, `sorted()`, `heapq`, `bisect`) istifadə edilmədən sıfırdan yazılıb.

### Quraşdırma və işə salma

Qrafiklərin generasiyası üçün `matplotlib` tələb olunur:

```bash
pip install matplotlib
```

Testlər, benchmark və qrafiklər (II Hissə — Variant B):

```bash
cd src/part2/tests
python tests.py
python benchmark.py all
python charts.py
```

Bütün nəticələr `results/` qovluğunda yaranır: CSV cədvəlləri və PNG qrafiklər.

---

## Qovluq Strukturu

Hər hissədə əsas kodlar və test/benchmark faylları ayrı saxlanılır: part1-də lab qovluqları yanında `tests/` qovluğu, part2-də isə əsas kod tək `main.py` faylında (mühərrik + əlaqəli funksiyalar birlikdə), testlər `tests/` qovluğundadır.

```
├── src/
│   ├── part1/               # I Hissə — laboratoriya portfeli
│   │   ├── lab1/            # LinkedList
│   │   ├── lab2/            # Playlist (LinkedList), Stack, Queue
│   │   ├── lab3/            # FIFO və prioritet növbələr
│   │   ├── lab4/            # Heş cədvəlləri
│   │   └── tests/           # lab 2–4 benchmark skriptləri
│   └── part2/               # II Hissə — Variant B
│       ├── main.py          # əsas kod: model + funksiyalar + mühərrik birlikdə
│       └── tests/           # testlər + benchmark + qrafiklər
└── results/                 # benchmark çıxışları (CSV + PNG)
```

## I Hissə — Portfolio

| Mövzu | Lab | Fayllar | Orijinal repo |
|---|---|---|---|
| Xətti struktur — LinkedList | Lab 1 | `linkedlist.py`, `linkedlist-task10.py` | [VSA1-Lab1-LinkedList](https://github.com/Abdullayews/VSA1-Lab1-LinkedList) |
| Xətti struktur — Stack, Queue | Lab 2 | `playlist.py`, `undo_stack.py`, `print_queue.py` | [VSA1-Lab2-LinkedList](https://github.com/Abdullayews/VSA1-Lab2-LinkedList) |
| Xətti struktur — prioritet növbələr | Lab 3 | `pharmacy_queue.py`, `bus_stop.py` | [VSA1-Lab3-LinkedList](https://github.com/Abdullayews/VSA1-Lab3-LinkedList) |
| Axtarış/heş strukturu | Lab 4 | `task1_separate_chaining.py`, `task2_open_addressing.py` | [VSA1-Lab4-LinkedList](https://github.com/Abdullayews/VSA1-Lab4-LinkedList) |

Lab faylları orijinal repolardan dəyişdirilmədən götürülüb. Lab 2–4-ün benchmark skriptləri `src/part1/tests/` qovluğundadır (`lab2_benchmark.py`, `lab3_benchmark.py`, `lab4_benchmark.py`).

Çeşidləmə alqoritmləri (Insertion, Merge, Quick Sort) və qeyri-xətti struktur (BST) II Hissənin tərkibində — `src/part2/` — reallaşdırılıb.

## II Hissə — Variant B: E-Ticarət Mühərriki

| Fayl | Yer | Təyinatı |
|---|---|---|
| `main.py` | `src/part2/` | Variant B-nin bütün kodu bir faylda: məhsul modeli, Insertion/Merge/Quick Sort, ayrı zəncirli heş cədvəli, BST və kataloq mühərriki |
| `tests.py` | `tests/` | 17 test ssenarisi (unit + edge cases) |
| `benchmark.py` | `tests/` | Empirik performans ölçmələri |
| `charts.py` | `tests/` | PNG qrafiklərin generasiyası |

`results/` qovluğunun məzmunu:

| Fayl | Məzmun |
|---|---|
| `benchmark_sorting.csv` | 3 alqoritm × 3 giriş növü × 6 N üçün icra müddətləri və stabillik |
| `benchmark_structures.csv` | Heş / BST / xətti axtarış müqayisəsi + yaddaş sərfiyyatı |
| `benchmark_bst_height.csv` | BST hündürlüyü: təsadüfi vs sıralı əlavə |
| `chart_runtime_random.png`, `chart_runtime_inputs.png` | Çeşidləmə müddəti qrafikləri |
| `chart_structures.png`, `chart_bst_height.png` | Struktur müqayisəsi və BST hündürlüyü qrafikləri |
