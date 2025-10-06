import hashlib
import multichain
import json
import time
import threading

rpcuser = "multichainrpc"
rpcpassword = "BZxVswyjHY6gZf8RrDPNmdcPAmbdZ37gEADXmoE4XemW"
rpchost = "127.0.0.1"
rpcport = "4340"
chainname = "chain4"

mc = multichain.MultiChainClient(rpchost, rpcport, rpcuser, rpcpassword)
server_address = mc.getaddresses()[0]  # Use the first address

print("Using address:", server_address)

# shared dictionary for storing results
results = {}
results_lock = threading.Lock()
winner_lock = threading.Lock()
winner_thread = {"id": None}  # keep track of which thread wins


# === Proof of Work function (all solve, only one issues) ===
def proof_of_work(data, difficulty, thread_id, log_interval=100000):
    nonce = 0
    prefix = '0' * (difficulty * 2)
    start_time = time.time()

    while True:
        text = f"{data}{nonce}".encode()
        hash_value = hashlib.sha256(text).hexdigest()

        # log progress every log_interval
        if nonce % log_interval == 0:
            print(f"[Thread {thread_id}] Nonce: {nonce}, Hash: {hash_value[:12]}...")

        if hash_value.startswith(prefix):
            end_time = time.time()
            time_taken = round(end_time - start_time, 4)

            with winner_lock:
                if winner_thread["id"] is None:
                    # this thread is the first solver (winner)
                    winner_thread["id"] = thread_id

                    print(f"\n🏆 Thread {thread_id} is the WINNER!")
                    print(f"Nonce: {nonce}")
                    print(f"Hash: {hash_value}")
                    print(f"Time Taken: {time_taken} seconds\n")

                    txid = mc.issue(server_address, {"name": "creditcoin53"}, 10, 0.01)

                    if mc.success() and txid:
                        txid_hash = hashlib.sha256(txid.encode()).hexdigest()
                        print("Issued 10 creditcoin coins, txid:", txid)
                        print("SHA256 hash of txid:", txid_hash)

                        with results_lock:
                            results[thread_id] = {
                                "status": "winner",
                                "nonce": nonce,
                                "hash": hash_value,
                                "time_taken": time_taken,
                                "txid": txid,
                                "txid_hash": txid_hash,
                            }
                    else:
                        print("Error issuing coins!")
                        print("Error code:", mc.errorcode())
                        print("Error message:", mc.errormessage())
                        with results_lock:
                            results[thread_id] = {
                                "status": "winner",
                                "nonce": nonce,
                                "hash": hash_value,
                                "time_taken": time_taken,
                                "txid": None,
                                "txid_hash": None,
                            }

                else:
                    # this thread solved but is not the winner
                    print(f"✅ Thread {thread_id} also solved (not winner).")
                    print(f"Nonce: {nonce}")
                    print(f"Hash: {hash_value}")
                    print(f"Time Taken: {time_taken} seconds\n")

                    with results_lock:
                        results[thread_id] = {
                            "status": "solved",
                            "nonce": nonce,
                            "hash": hash_value,
                            "time_taken": time_taken,
                        }
            break  # this thread exits loop

        nonce += 1


# === Main function to run multiple threads ===
def run_pow_in_threads(data, difficulty=2, num_threads=3):
    threads = []

    for i in range(num_threads):
        t = threading.Thread(target=proof_of_work, args=(data, difficulty, i+1))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    # Write all results to JSON once all threads finish
    with open("pow_results.json", "w") as f:
        json.dump(results, f, indent=4)


# === Example Usage ===
if __name__ == "__main__":
    run_pow_in_threads("Shahbaz", difficulty=3, num_threads=3)
