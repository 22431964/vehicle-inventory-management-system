"""A simple hash table using separate chaining for collision handling."""
class HashTable:
    def __init__(self, capacity=17):
        if capacity < 1:
            raise ValueError("Capacity must be positive.")
        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]
        self.size = 0

    def _index(self, key):
        return hash(str(key).strip().upper()) % self.capacity

    def put(self, key, value):
        normalised = str(key).strip().upper()
        index = self._index(normalised)
        bucket = self.buckets[index]
        for position, (stored_key, _) in enumerate(bucket):
            if stored_key == normalised:
                bucket[position] = (normalised, value)
                return
        bucket.append((normalised, value))
        self.size += 1

    def get(self, key, default=None):
        normalised = str(key).strip().upper()
        for stored_key, value in self.buckets[self._index(normalised)]:
            if stored_key == normalised:
                return value
        return default

    def remove(self, key):
        normalised = str(key).strip().upper()
        bucket = self.buckets[self._index(normalised)]
        for position, (stored_key, value) in enumerate(bucket):
            if stored_key == normalised:
                del bucket[position]
                self.size -= 1
                return value
        return None

    def values(self):
        return [value for bucket in self.buckets for _, value in bucket]

    def __len__(self):
        return self.size
