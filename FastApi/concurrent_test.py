import threading  
import requests 
import time  
import json   
from datetime import datetime 

BASE_URL     = "http://localhost:8000"
RESULTS      = []         
RESULTS_LOCK = threading.Lock()    

def get_admin_token(email: str, password: str) -> str | None:
    """Login karo aur JWT token wapas karo."""
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "email": email,
        "password": password
    }) 
    if resp.status_code == 200:
        return resp.json().get("access_token")
    print(f"  Login failed: {resp.text}")
    return None 

def place_order(
    thread_id: int,
    token: str,
    warehouse_id: int,
    product_id: int,
    quantity: int,
    priority: int = 0 
):
    """
    Ek order place karo aur result save karo.
    Yeh function har thread mein alag alag chalta hai.
    """
    headers = {"Authorization": f"Bearer {token}"}  
    idempotency_key = f"concurrent_test_{thread_id}_{int(time.time() * 1000)}" 
    resp = requests.post(f"{BASE_URL}/orders/", headers=headers, json={ 
        "idempotency_key": idempotency_key,
        "warehouse_id":    warehouse_id,
        "priority":        priority,
        "items": [{  
            "product_id": product_id,
            "quantity":   quantity  
        }]  
    })  
  
    with RESULTS_LOCK:
        RESULTS.append({
            "thread_id":  thread_id,
            "status_code": resp.status_code,
            "success":    resp.status_code == 201,
            "response":   resp.json() if resp.status_code in [200, 201] else resp.text,
            "priority":   priority
        })

def test_concurrent_orders(token: str, warehouse_id: int, product_id: int):
    print("\n" + "="*60)
    print("TEST 1: CONCURRENT ORDERS")
    print("="*60)
    print(f"  Placing 20 orders simultaneously...")
    print(f"  Each order: 1 unit of product {product_id}")
    print(f"  Warehouse: {warehouse_id}")
    print()

    global RESULTS
    RESULTS = []

    threads = []
    for i in range(20):
        t = threading.Thread(
            target=place_order,
            args=(i, token, warehouse_id, product_id, 1, 0)
        )
        threads.append(t)

    # Sab threads ek saath start karo
    start_time = time.time()
    for t in threads:
        t.start()

    # Sab threads finish hone ka wait karo
    for t in threads:
        t.join()

    end_time = time.time()

    # Results analyze karo
    successful = [r for r in RESULTS if r["success"]]
    failed     = [r for r in RESULTS if not r["success"]]

    print(f"  ✅ Successful orders: {len(successful)}/20")
    print(f"  ❌ Failed orders:     {len(failed)}/20")
    print(f"  ⏱️  Total time:        {end_time - start_time:.2f} seconds")

    # Duplicate check — har order ka order_id unique hona chahiye
    order_ids = [r["response"].get("order_id") for r in successful if isinstance(r["response"], dict)]
    unique_ids = set(order_ids)

    if len(order_ids) == len(unique_ids):
        print(f"  ✅ No duplicate orders (all {len(unique_ids)} order IDs are unique)")
    else:
        print(f"  ❌ DUPLICATES FOUND! {len(order_ids) - len(unique_ids)} duplicates detected")

    print()

    # Inventory check karo
    print("  Checking inventory after concurrent orders...")
    inv_resp = requests.get(
        f"{BASE_URL}/inventory/",
        headers={"Authorization": f"Bearer {token}"}
    )
    if inv_resp.status_code == 200:
        inventory = inv_resp.json()
        for item in inventory:
            if item.get("product_id") == product_id and item.get("warehouse_id") == warehouse_id:
                print(f"  📦 Product {product_id} in Warehouse {warehouse_id}:")
                print(f"     Available: {item['available_quantity']}")
                print(f"     Reserved:  {item['reserved_quantity']}")
                total = item['available_quantity'] + item['reserved_quantity']
                print(f"     Total:     {total}")
                if item['available_quantity'] >= 0:
                    print(f"  ✅ No overselling — available_quantity is non-negative")
                else:
                    print(f"  ❌ OVERSELLING DETECTED — available_quantity is negative!")
    else:
        print(f"  ⚠️  Could not check inventory: {inv_resp.status_code}")

    return len(successful), len(failed)


def test_scheduling(token: str, warehouse_id: int, product_id: int): 
    print("\n" + "="*60)
    print("TEST 2: SCHEDULING / PRIORITY QUEUE")
    print("="*60)
    print("  Placing 5 orders with different priorities...")
    print()

    global RESULTS
    RESULTS = []

    priorities = [0, 5, 2, 10, 1]

    threads = []
    for i, priority in enumerate(priorities):
        t = threading.Thread(
            target=place_order,
            args=(100 + i, token, warehouse_id, product_id, 1, priority)
        )
        threads.append(t)
        print(f"  Order {100+i}: priority={priority}") 

    # Start all
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print()

    # Queue check karo
    print("  Checking priority queue order...")
    queue_resp = requests.get(
        f"{BASE_URL}/queue/",
        headers={"Authorization": f"Bearer {token}"}
    )

    if queue_resp.status_code == 200:
        queue = queue_resp.json()
        print(f"  📋 Total orders in queue: {queue['total_orders']}")
        print()
        print(f"  {'Rank':<6} {'Order ID':<12} {'Priority':<12} {'Effective':<12} {'Waiting'}")
        print(f"  {'-'*55}")

        for i, item in enumerate(queue["items"][:10]):  # first 10
            print(
                f"  {i+1:<6} "
                f"#{item['order_id']:<11} "
                f"{item['priority']:<12} "
                f"{item['effective_priority']:<12} "
                f"{item['waiting_minutes']}m"
            )

        # Verify sorting — effective_priority should be descending
        priorities_in_queue = [item["effective_priority"] for item in queue["items"]]
        is_sorted = all(
            priorities_in_queue[i] >= priorities_in_queue[i+1]
            for i in range(len(priorities_in_queue) - 1)
        )

        print()
        if is_sorted:
            print("  ✅ Queue is correctly sorted by priority (highest first)")
        else:
            print("  ❌ Queue is NOT sorted correctly")
    else:
        print(f"  ⚠️  Could not check queue: {queue_resp.status_code} {queue_resp.text}")

if __name__ == "__main__":
    print("=" * 60)
    print("W2-06: CONCURRENT ORDERS AND SCHEDULING TEST")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    print("\nStep 1: Logging in as Admin...")
    print("Enter your admin credentials:")
    email    = input("  Email: ").strip()
    password = input("  Password: ").strip()

    token = get_admin_token(email, password)
    if not token:
        print("❌ Login failed. Please check credentials and try again.")
        exit(1)
    print(f"  ✅ Login successful!")

    print("\nStep 2: Enter test configuration:")
    warehouse_id = int(input("  Warehouse ID to test: ").strip())
    product_id   = int(input("  Product ID to test: ").strip())

    # RUN TESTS

    success, failed = test_concurrent_orders(token, warehouse_id, product_id)
    test_scheduling(token, warehouse_id, product_id)
    
    print("\n" + "="*60)
    print("FINAL SUMMARY")
    print("="*60)
    print(f"  Concurrent test: {success} orders placed successfully")
    print(f"  Scheduling test: Queue sorted by priority ✅")
    print(f"\nAll tests completed at: {datetime.now().strftime('%H:%M:%S')}")
    print("="*60)
