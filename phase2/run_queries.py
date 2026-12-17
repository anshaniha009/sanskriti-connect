"""Runs 10 test queries (each in a fresh bot unless marked) and prints answer + time."""
import time
from chatbot import Chatbot

QUERIES = [
    ["I love kathak, what careers can I explore?"],
    ["roles in museums"],
    ["routes for visual arts"],
    ["can I do BPA music?", "I like singing", "I am in class 12"],
    ["can I do BPA music?", "I like singing", "I am in class 10"],
    ["I like painting and I am in class 12", "Why?"],
    ["what jobs are there if i enjoy drawing"],
    ["Write Python code to sort a list"],
    ["hello"],
    ["I completed BPA and play tabla, what can I be?"],
]
for i, convo in enumerate(QUERIES, 1):
    bot = Chatbot()
    print(f"\n=== Query {i} ===")
    for q in convo:
        t0 = time.perf_counter()
        a = bot.reply(q)
        print(f"> {q}\n{a}\n({time.perf_counter() - t0:.4f}s)")
