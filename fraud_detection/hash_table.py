"""A small hash table using separate chaining (lists in each bucket)."""


class HashTable:
    def __init__(self, capacity=101):
        self.capacity = max(7, int(capacity))
        self.buckets = [[] for _ in range(self.capacity)]
        self.size = 0

    def _index(self, key):
        return hash(str(key)) % self.capacity

    def put(self, key, value):
        bucket = self.buckets[self._index(key)]
        for i, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self.size += 1

    def get(self, key, default=None):
        for stored_key, value in self.buckets[self._index(key)]:
            if stored_key == key:
                return value
        return default

    def remove(self, key):
        bucket = self.buckets[self._index(key)]
        for i, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                del bucket[i]
                self.size -= 1
                return True
        return False

    def __len__(self):
        return self.size
