"""Custom FIFO queue implemented with a Python list and front index."""


class Queue:
    def __init__(self):
        self._items = []
        self._front = 0

    def enqueue(self, item):
        self._items.append(item)

    def dequeue(self):
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        item = self._items[self._front]
        self._front += 1
        if self._front > 32 and self._front * 2 >= len(self._items):
            self._items = self._items[self._front:]
            self._front = 0
        return item

    def peek(self):
        if self.is_empty():
            raise IndexError("peek from empty queue")
        return self._items[self._front]

    def is_empty(self):
        return self._front >= len(self._items)

    def __len__(self):
        return len(self._items) - self._front

    def to_list(self):
        return list(self._items[self._front:])
