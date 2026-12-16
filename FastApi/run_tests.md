# W2-06: Concurrent Orders and Scheduling Test

## How to Run

### Step 1 — Backend start karo
```bash
cd FastApi
uvicorn app.main:app --reload
```

### Step 2 — New terminal mein test run karo
```bash
cd FastApi
python concurrent_test.py
```

### Step 3 — Input dena hoga
```
Email:        → apna admin email
Password:     → apna admin password
Warehouse ID: → koi existing warehouse ID (e.g. 1)
Product ID:   → koi existing product ID (e.g. 1)
```

---

## What Gets Tested

### TEST 1 — Concurrent Orders
- 20 threads simultaneously order place karte hain
- Verify: koi overselling nahi hua (available_quantity >= 0)
- Verify: koi duplicate orders nahi bane

### TEST 2 — Scheduling
- 5 orders different priorities ke saath place hote hain
- Queue check hoti hai
- Verify: highest priority order queue mein pehle hai

---

## Expected Output
```
TEST 1: CONCURRENT ORDERS
  Successful orders: X/20
  No duplicate orders ✅
  No overselling ✅

TEST 2: SCHEDULING / PRIORITY QUEUE
  Queue correctly sorted by priority ✅
```

---

## Note
- Backend aur DB dono running hone chahiye
- Warehouse aur Product DB mein exist karne chahiye
